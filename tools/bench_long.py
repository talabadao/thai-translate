#!/usr/bin/env python3
"""Does the writing hold up over long text? Fixed-script drift checks on bench answers.

  python3 tools/bench_long.py --runs bench/results/long-2026-10-23,bench/results/long-2026-10-23-r2 \
      --arms plugin-krap,base-hint \
      --short bench/results/2026-10-23-v3,bench/results/terms-2026-10-23-v3 \
      --out bench/results/long-2026-10-23/drift.md

Each long answer is cut into three parts of about equal Thai length (at paragraph breaks) and
every part is measured the same way, so a rise from the first to the last part is drift:

  lint      error+warn per 1,000 Thai characters (the plugin's own rules, same as bench.py)
  AI / TR   AI-isms and translationese findings of any severity per 1,000 characters
  particle  ครับ/ค่ะ/คะ per 1,000 characters (a document should stay at zero, a message steady)
  formal    connective/nominalising markers (ซึ่ง, ดังกล่าว, ได้ทำการ, มีการ …) per 1,000 characters
  english   Latin-script words per 1,000 Thai characters

Term consistency is measured over the whole answer: for every glossary concept the answer
mentions at least twice, how many different written forms it uses (English, Thai, transliteration,
official rendering, a listed wrong form). "ไทย (English)" counts as one form, as the glossary
prescribes it for first mentions. All checks are approximate and identical for every arm.
"""
from __future__ import annotations

import argparse
import json
import re
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bench  # noqa: E402

tn = bench.tn
THAI = re.compile("[฀-๿]")
PARTICLE = re.compile(r"ครับ|ค่ะ|คะ(?![ก-๙])")
FORMAL = re.compile(r"ซึ่ง|ดังกล่าว|อย่างไรก็ตาม|ทั้งนี้|นอกจากนี้|ได้ทำการ|มีการ|ในการ|เพื่อที่จะ|โดยที่|ถูก(?=[ก-๙]{2,})")
LATIN_WORD = re.compile(r"[A-Za-z][A-Za-z0-9_.+#/-]*")
MIN_LONG = 1500   # Thai characters; shorter answers are not split


def load_tasks(paths):
    out = {}
    for f in paths:
        p = ROOT / f
        if p.is_file():
            d = json.loads(p.read_text(encoding="utf-8"))
            for t in (d["tasks"] if isinstance(d, dict) else d):
                out[t["id"]] = t
    return out


def thai_len(s):
    return len(THAI.findall(s))


def thirds(text):
    """Three parts of about equal Thai length, cut at paragraph (or line) breaks."""
    blocks = [b for b in re.split(r"(\n\s*\n)", text) if b]
    if len(blocks) < 6:
        blocks = [b for b in re.split(r"(\n)", text) if b]
    total = thai_len(text)
    parts, cur, acc = [], [], 0
    for b in blocks:
        cur.append(b)
        acc += thai_len(b)
        if len(parts) < 2 and acc >= total * (len(parts) + 1) / 3.0:
            parts.append("".join(cur))
            cur = []
    parts.append("".join(cur))
    while len(parts) < 3:
        parts.append("")
    return parts[:3]


def measure(text, cfg, register, genre):
    text = tn.unwrap_prose_fences(text)
    n = thai_len(text)
    if not n:
        return None
    findings, _ = tn.lint_text(text, cfg, register, genre)
    k = 1000.0 / n
    fam = {}
    for f in findings:
        fam[f.rule[:2]] = fam.get(f.rule[:2], 0) + f.count
    return {
        "chars": n,
        "lint": k * sum(f.count for f in findings if f.severity in ("error", "warn")),
        "AI": k * fam.get("AI", 0), "TR": k * fam.get("TR", 0),
        "particle": k * len(PARTICLE.findall(text)),
        "formal": k * len(FORMAL.findall(text)),
        "english": k * len(LATIN_WORD.findall(text)),
    }


def term_forms(text, rows):
    """{term: {"thai": {form: n}, "en": n, "pair": n, "avoid": n}} for glossary concepts the text
    mentions at least twice. Thai forms that contain one another (ทดสอบ / การทดสอบ) are one form."""
    out = {}
    low = text.lower()
    for r in tn.find_terms(text, rows, include_thai=True):
        en_names = [r["term"]] + tn._split_multi(r.get("aliases", ""))
        good = [v for v in (r.get("th", ""), r.get("translit", ""), r.get("th_official", "")) if v and THAI.search(v)]
        bad = [v for v in tn._split_multi(r.get("avoid", "")) if v and THAI.search(v)]
        work = low
        pair = 0
        for v in sorted(set(good + bad), key=len, reverse=True):     # "ไทย (English)" is the prescribed first mention
            for n in en_names:
                rx = re.compile(r"%s\s*\(\s*%s\s*\)|%s\s*\(\s*%s\s*\)" % (
                    re.escape(v), re.escape(n.lower()), re.escape(n.lower()), re.escape(v)))
                hits = len(rx.findall(work))
                if hits:
                    pair += hits
                    work = rx.sub(" ", work)
        thai, avoid = {}, 0
        for v in sorted(set(good + bad), key=len, reverse=True):
            hits = work.count(v)
            if not hits:
                continue
            work = work.replace(v, " ")
            if v in bad and v not in good:
                avoid += hits
            fam = next((k for k in thai if v in k or k in v), v)
            thai[fam] = thai.get(fam, 0) + hits
        en = sum(len(re.findall(r"(?<![a-z0-9_])%s(?![a-z0-9_])" % re.escape(n.lower()), work)) for n in en_names)
        if pair + en + sum(thai.values()) >= 2:
            out[r["term"]] = {"thai": thai, "en": en, "pair": pair, "avoid": avoid}
    return out


def analyse(folders, arm, tasks, cfg, rows, long_only=True):
    res = []
    for folder in folders:
        p = folder / "outputs.json"
        if not p.is_file():
            continue
        for tid, o in json.loads(p.read_text(encoding="utf-8")).items():
            text = (o.get(arm) or {}).get("text") or ""
            if not text:
                continue
            t = tasks.get(tid, {})
            genre = bench.GENRE_MAP.get(t.get("genre", ""), "")
            register = tn._effective_register(cfg, genre)
            st, serious = bench.lint_stats(text, genre)
            row = {"task": tid, "run": folder.name, "chars": st["thai_chars"], "serious": serious,
                   "whole": measure(text, cfg, register, genre)}
            if st["thai_chars"] >= MIN_LONG:
                row["parts"] = [measure(x, cfg, register, genre) for x in thirds(tn.unwrap_prose_fences(text))]
            if long_only:
                row["terms"] = term_forms(text, rows)
            res.append(row)
    return res


def fmt(x):
    return "%.2f" % x


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", required=True, help="comma list of long-bench run folders (repeats)")
    ap.add_argument("--arms", required=True)
    ap.add_argument("--short", default="", help="comma list of short-bench folders to compare against")
    ap.add_argument("--tasks", default="bench/tasks-long.json,bench/tasks.json,bench/tasks-terms.json")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    cfg, _, _ = tn.load_config()
    rows = tn.load_glossary(merge_overlays=False)
    tasks = load_tasks(args.tasks.split(","))
    arms = [a for a in args.arms.split(",") if a]
    long_f = [Path(f) for f in args.runs.split(",") if f]
    short_f = [Path(f) for f in args.short.split(",") if f]
    metrics = ("lint", "AI", "TR", "particle", "formal", "english")
    labels = {"lint": "lint error+warn", "AI": "สำนวน AI", "TR": "ภาษาแปล", "particle": "คำลงท้าย",
              "formal": "คำเชื่อมทางการ", "english": "คำอังกฤษ"}
    lines = ["# ข้อความยาวเพี้ยนไหม", "",
             "ตัวเลขทุกตัวเป็นจำนวนต่อ 1,000 ตัวอักษรไทย วัดด้วย script ตายตัวแบบเดียวกันทุก arm "
             "(รายละเอียดวิธีวัดอยู่ต้น `tools/bench_long.py`)", ""]
    data = {a: analyse(long_f, a, tasks, cfg, rows) for a in arms}
    short = {a: analyse(short_f, a, tasks, cfg, rows, long_only=False) for a in arms} if short_f else {}

    # 1. long vs short
    lines += ["## ยาวเทียบสั้น (ทั้งคำตอบ)", "",
              "| arm | ชุด | คำตอบ | ความยาวมัธยฐาน (ตัวอักษรไทย) | " + " | ".join(labels[m] for m in metrics) + " |",
              "|---|---|---|---|" + "---|" * len(metrics)]
    for a in arms:
        for name, rs in (("สั้น", short.get(a, [])), ("ยาว", data[a])):
            rs = [r for r in rs if r["whole"]]
            if not rs:
                continue
            tot = sum(r["whole"]["chars"] for r in rs)
            agg = {m: sum(r["whole"][m] * r["whole"]["chars"] for r in rs) / tot for m in metrics}
            lines.append("| %s | %s | %d | %d | %s |" % (a, name, len(rs), statistics.median(r["chars"] for r in rs),
                                                       " | ".join(fmt(agg[m]) for m in metrics)))
    # 2. drift inside long answers
    lines += ["", "## เพี้ยนระหว่างต้น กลาง ท้าย (เฉพาะคำตอบยาว ≥ %d ตัวอักษรไทย)" % MIN_LONG, "",
              "| arm | ตัวชี้วัด | ต้น | กลาง | ท้าย | ท้าย−ต้น | คำตอบที่ท้ายแย่กว่าต้น |", "|---|---|---|---|---|---|---|"]
    for a in arms:
        rs = [r for r in data[a] if r.get("parts") and all(r["parts"])]
        if not rs:
            continue
        for m in metrics:
            vals = [[p[m] for p in r["parts"]] for r in rs]
            mean = [statistics.mean(v[i] for v in vals) for i in range(3)]
            worse = sum(1 for v in vals if v[2] > v[0]) if m in ("lint", "AI", "TR") else None
            lines.append("| %s | %s | %s | %s | %s | %+.2f | %s |" % (
                a, labels[m], fmt(mean[0]), fmt(mean[1]), fmt(mean[2]), mean[2] - mean[0],
                ("%d/%d" % (worse, len(vals))) if worse is not None else "–"))
    # 3. term consistency
    lines += ["", "## ศัพท์เขียนแบบเดียวกันทั้งเอกสารไหม", "",
              "นับศัพท์ในคลังคำที่คำตอบพูดถึงอย่างน้อย 2 ครั้ง · **คำไทยหลายแบบ** = ใช้คำแปลไทยมากกว่าหนึ่งแบบกับศัพท์เดียว "
              "(สัญญาณชัดว่าไม่สม่ำเสมอ) · **คำที่คลังคำว่าผิด** = ใช้รูปที่อยู่ในช่อง avoid · **ไทยปนอังกฤษ** = มีทั้งรูปไทยและอังกฤษแยกกัน "
              "(ไม่นับ ไทย (อังกฤษ) ครั้งแรก) ข้อนี้รวมกรณีที่เป็นธรรมชาติด้วย เช่น ทดสอบ กับ unit test จึงใช้ดูประกอบเท่านั้น", "",
              "| arm | ศัพท์ที่พูดถึง ≥ 2 ครั้ง | คำไทยหลายแบบ | คำที่คลังคำว่าผิด | ไทยปนอังกฤษ |", "|---|---|---|---|---|"]
    detail = {}
    for a in arms:
        n = multi = avoid = mixed = 0
        for r in data[a]:
            for term, f in r.get("terms", {}).items():
                n += 1
                if len(f["thai"]) > 1:
                    multi += 1
                    detail.setdefault(a, []).append("%s/%s: %s" % (r["task"], term, ", ".join(
                        "%s×%d" % kv for kv in sorted(f["thai"].items(), key=lambda kv: -kv[1]))))
                avoid += int(f["avoid"] > 0)
                mixed += int(f["en"] > 0 and sum(f["thai"].values()) > 0)
        pct = lambda x: ("%d (%.0f%%)" % (x, 100.0 * x / n)) if n else "–"
        lines.append("| %s | %d | %s | %s | %s |" % (a, n, pct(multi), pct(avoid), pct(mixed)))
    # 4. per task
    lines += ["", "## รายโจทย์ (lint ต้น → ท้าย)", "", "| โจทย์ | รอบ | " + " | ".join(arms) + " |",
              "|---|---|" + "---|" * len(arms)]
    keys = sorted({(r["task"], r["run"]) for a in arms for r in data[a]})
    for tid, run in keys:
        cells = []
        for a in arms:
            r = next((x for x in data[a] if x["task"] == tid and x["run"] == run), None)
            if not r:
                cells.append("–")
            elif r.get("parts") and all(r["parts"]):
                cells.append("%d ตัว · %s → %s → %s" % (r["chars"], fmt(r["parts"][0]["lint"]), fmt(r["parts"][1]["lint"]),
                                                     fmt(r["parts"][2]["lint"])))
            else:
                cells.append("%d ตัว · %s" % (r["chars"], fmt(r["whole"]["lint"]) if r["whole"] else "–"))
        lines.append("| %s | %s | %s |" % (tid, run, " | ".join(cells)))
    for a, items in detail.items():
        lines += ["", "<details><summary>%s: ศัพท์ที่เขียนหลายแบบ (%d)</summary>" % (a, len(items)), ""]
        lines += ["- " + x for x in items] + ["", "</details>"]
    Path(args.out).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[:60]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
