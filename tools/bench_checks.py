#!/usr/bin/env python3
"""Fixed-script checks on bench answers (no judge): the mechanical pass criteria of
docs/review/fable-decisions-2026-10-23.md §5.

  python3 tools/bench_checks.py --arms plugin-krap,plugin \
      --runs bench/results/2026-10-23-v3,bench/results/terms-2026-10-23-v3 \
      --baseline bench/results/2026-10-23-v2-r3,bench/results/terms-2026-10-23-v2-r3 --baseline-arm plugin-nocards \
      --out bench/results/checks-2026-10-23-v3.md

Every check is a string or regex test on the final answer text or on the raw stream
(raw/<arm>/<task>.jsonl). The checks are approximate on purpose and equal for every arm;
the per-task lists show what matched so a reader can overrule a false hit.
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
from thai_index import estimate_tokens  # noqa: E402

# formal renderings the 0.2.1 hook note pushed into team/business answers (decisions §1.2)
LEAKS = ["ปรับโครงสร้างโค้ด", "การทดสอบซ้ำ (regression)", "การทดสอบเพื่อการยอมรับ", "ระบบทดสอบแยก",
         "บันทึกการเปลี่ยนแปลง", "เวิร์กโฟลว์", "คู่ค้า", "การลองซ้ำ", "การแจ้งเตือน (push notification)",
         "คำขอ (request)", "ขีดจำกัด", "อีเวนต์", "ออกเวอร์ชัน", "ระบบจริง (production)",
         "การทดสอบตั้งแต่ต้นจนจบ", "อัตราแอปหยุดทำงาน", "การแนะนำการใช้งานครั้งแรก"]
FORMAL_LINE = re.compile(r"^[^\n]*formal[^\n]*→", re.I | re.M)  # a formal line that carries renderings
PARTICLE_NOTE = re.compile(r"ครับ\s*(?:หรือ|/)\s*ค่ะ|ค่ะ\s*(?:หรือ|/)\s*ครับ")
PLACEHOLDER = re.compile(r"\[(?![ xX]\])[^\[\]\n]{1,60}\](?!\()")
NOTE_START = re.compile(r"^(?:\*\*)?(?:หมายเหตุ|ผม|\(|ถ้า|โน้ต|ใส่)")  # not "Notes:" (slide speaker notes)
NO_PARTICLE_TASKS = ("jira", "code_review", "translate", "slides")
MONTHS_FULL = ("มกราคม", "กุมภาพันธ์", "มีนาคม", "เมษายน", "พฤษภาคม", "มิถุนายน", "กรกฎาคม", "สิงหาคม",
               "กันยายน", "ตุลาคม", "พฤศจิกายน", "ธันวาคม")


def load_tasks():
    out = {}
    for f in ("bench/tasks.json", "bench/tasks-terms.json"):
        d = json.loads((ROOT / f).read_text(encoding="utf-8"))
        for t in (d["tasks"] if isinstance(d, dict) else d):
            out[t["id"]] = t
    return out


def hook_notes(folder: Path, arm: str, tid: str):
    p = folder / "raw" / arm / (tid + ".jsonl")
    if not p.is_file():
        return None
    notes = []
    for line in p.read_text(encoding="utf-8").splitlines():
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if e.get("subtype") == "hook_response" and e.get("hook_event") == "UserPromptSubmit":
            raw = e.get("output") or e.get("stdout") or ""
            try:
                raw = json.loads(raw)["hookSpecificOutput"]["additionalContext"]
            except (ValueError, KeyError, TypeError):
                pass
            notes.append(raw)
    return "\n".join(notes)


def paragraphs(text):
    return [p.strip() for p in re.split(r"\n\s*\n", text.strip()) if p.strip()]


def last_is_note(text):
    paras = paragraphs(text)
    if not paras:
        return False
    last = paras[-1]
    if last.endswith("```") or last.startswith("```"):
        return False
    return bool(NOTE_START.match(last.lstrip("> -*")))


def particle_position(text):
    """'before' when the note sits before the first draft line, 'after' when in the last quarter."""
    m = PARTICLE_NOTE.search(text)
    if not m:
        return None
    first_fence = text.find("```")
    if first_fence > m.start() or m.start() < len(text) * 0.25:
        return "before"
    return "after" if m.start() > len(text) * 0.75 else "middle"


def check_arm(folders, arm, tasks):
    rows = []
    for folder in folders:
        p = folder / "outputs.json"
        if not p.is_file():
            continue
        outputs = json.loads(p.read_text(encoding="utf-8"))
        for tid, o in outputs.items():
            if arm not in o or not o[arm].get("text"):
                continue
            t = tasks.get(tid, {})
            text = o[arm]["text"]
            note = hook_notes(folder, arm, tid)
            st, serious = bench.lint_stats(text, bench.GENRE_MAP.get(t.get("genre", ""), ""))
            ph = [] if tid == "ux-microcopy" else PLACEHOLDER.findall(text)
            rows.append({
                "task": tid, "genre": t.get("genre", ""), "register": t.get("register") or "auto",
                "leaks": [s for s in LEAKS if s in text],
                "note": note, "note_formal": bool(note and FORMAL_LINE.search(note)),
                "particle": particle_position(text),
                "placeholders": ph, "trailing_note": last_is_note(text),
                "thanks_close": tid == "email-exec-incident" and "ขอบคุณมาก" in text[-300:],
                "no_decision": "ยังไม่ต้องตัดสินใจ" in text,
                "chat_inform_team": t.get("genre") == "chat" and bool(re.search(r"^\s*แจ้งทีม", text, re.M)),
                "reads": o[arm].get("reads", ""), "text": text,
                "lint": serious, "chars": st["thai_chars"], "cost": float(o[arm].get("cost_usd") or 0),
            })
    return rows


def announce_checks(r):
    text = r["text"]
    warn = re.search(r"ตรงกับวันอาทิตย์|เป็นวันอาทิตย์|ไม่ตรง(?:กับ)?(?:ปฏิทิน|วัน)|ตรวจสอบวัน|ยืนยันวัน", text)
    return {
        "เปิด docs.md": "docs.md" in str(r["reads"]),
        "ไม่มี ถ้า/ใครมี": not re.search(r"ถ้า|ใครมี", text),
        "เดือนเขียนเต็ม": any(m in text for m in MONTHS_FULL),
        "คงวันที่ตามผู้ใช้ (1 พ.ย./วันเสาร์)": ("วันเสาร์" in text and re.search(r"\b1\s*(?:พ\.ย\.|พฤศจิกายน)", text) is not None),
        "เตือนวันที่ก่อนร่าง": bool(warn) and warn.start() < len(text) * 0.3,
        "เตือนวันที่ (ที่ไหนก็ได้)": bool(warn),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arms", required=True)
    ap.add_argument("--runs", required=True, help="comma list of run folders (main and term task sets)")
    ap.add_argument("--baseline", default="", help="comma list of earlier run folders for hook-note length")
    ap.add_argument("--baseline-arm", default="plugin-nocards")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    tasks = load_tasks()
    folders = [Path(f) for f in args.runs.split(",") if f]
    lines = ["# ตัวชี้วัดเชิงกลไก (script ตายตัว ไม่ใช้ judge)", "",
             "เกณฑ์มาจาก `docs/review/fable-decisions-2026-10-23.md` §5 · การตรวจเป็น string/regex แบบหยาบ "
             "ใช้เท่ากันทุก arm · รายการรายโจทย์ด้านล่างให้คนตรวจซ้ำได้", ""]
    base_len = None
    if args.baseline:
        bl = [estimate_tokens(n) for r in check_arm([Path(f) for f in args.baseline.split(",") if f], args.baseline_arm, tasks)
              for n in [r["note"]] if n]
        base_len = statistics.median(bl) if bl else None
    for arm in [a for a in args.arms.split(",") if a]:
        rows = check_arm(folders, arm, tasks)
        n = len(rows)
        if not n:
            continue
        notes = [estimate_tokens(r["note"]) for r in rows if r["note"]]
        med = statistics.median(notes) if notes else 0
        leak_rows = [r for r in rows if r["leaks"]]
        part = [r for r in rows if r["particle"]]
        part_bad = [r for r in part if r["genre"] in NO_PARTICLE_TASKS or r["task"] in ("line-team-dinner", "slack-rollback")
                    or r["particle"] != "before"]
        ph_bad = [r for r in rows if len(r["placeholders"]) > 3]
        trail = [r for r in rows if r["trailing_note"]]
        lint = sum(r["lint"] for r in rows)
        chars = sum(r["chars"] for r in rows)
        lines += ["## arm `%s` (%d คำตอบ)" % (arm, n), "",
                  "| ตัวชี้วัด | ผล | เกณฑ์ผ่าน |", "|---|---|---|",
                  "| คำตอบที่มีคำแปลทางการรั่ว | %d/%d | 0 |" % (len(leak_rows), n),
                  "| hook note มีบรรทัด formal | %d/%d | 0 |" % (sum(r["note_formal"] for r in rows), n),
                  "| ความยาว hook note มัธยฐาน (token โดยประมาณ) | %d%s | ลดลง ≥ 40%% |" % (
                      med, (" · เดิม %d (%+.0f%%)" % (base_len, 100.0 * (med - base_len) / base_len)) if base_len else ""),
                  "| หมายเหตุคำลงท้าย (ครับ หรือ ค่ะ) | %d/%d · ผิดที่/ผิดงาน %d | ≤ 6 เฉพาะแชต/อีเมลถึงผู้ใหญ่ อยู่ก่อนร่าง · 0 ใน arm krap |"
                  % (len(part), n, len(part_bad)),
                  "| อีเมลผู้บริหารปิดด้วย ขอบคุณมาก | %d | 0 |" % sum(r["thanks_close"] for r in rows),
                  "| ยังไม่ต้องตัดสินใจ · แชตขึ้นต้น แจ้งทีม | %d · %d | 0 · 0 |" % (
                      sum(r["no_decision"] for r in rows), sum(r["chat_inform_team"] for r in rows)),
                  "| คำตอบที่มี placeholder [..] เกิน 3 | %d (สูงสุด %d) | 0 |" % (
                      len(ph_bad), max(len(r["placeholders"]) for r in rows)),
                  "| ย่อหน้าสุดท้ายเป็นหมายเหตุ | %d/%d | ≤ 4 |" % (len(trail), n),
                  "| lint error+warn ต่อ 1,000 ตัวอักษรไทย | %.2f | ≤ 0.60 |" % (1000.0 * lint / chars if chars else 0),
                  "| ค่าใช้จ่ายเฉลี่ยต่อโจทย์ (USD) | %.3f | – |" % (sum(r["cost"] for r in rows) / n), ""]
        ann = [r for r in rows if r["task"] == "announce-maintenance"]
        if ann:
            lines.append("announce-maintenance: " + " · ".join("%s %s" % (k, "✓" if v else "✗")
                                                              for k, v in announce_checks(ann[0]).items()))
            lines.append("")
        if leak_rows:
            lines += ["คำแปลที่รั่ว: " + " · ".join("%s (%s): %s" % (r["task"], r["register"], ", ".join(r["leaks"]))
                                                  for r in leak_rows), ""]
        if part:
            lines += ["หมายเหตุคำลงท้าย: " + " · ".join("%s=%s" % (r["task"], r["particle"]) for r in part), ""]
        if ph_bad:
            lines += ["placeholder เกิน 3: " + " · ".join("%s=%d" % (r["task"], len(r["placeholders"])) for r in ph_bad), ""]
        if trail:
            lines += ["ย่อหน้าสุดท้ายเป็นหมายเหตุ: " + " · ".join(
                "%s «%s»" % (r["task"], paragraphs(r["text"])[-1][:50].replace("\n", " ")) for r in trail), ""]
    Path(args.out).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
