#!/usr/bin/env python3
"""Compare bench rounds (the rounds in tools/bench_copilot.py) judge by judge, for any judge.

  python3 tools/bench_rounds.py --rounds v4,v5,v6 --judges opus,haiku,fable \
      --out bench/results/rounds-v4-v6.md

Per round and task group: wins-losses-ties of plugin-krap against base-hint for each judge
(both orders must agree, as in bench.py judge) and for the strict majority of the judges
(more than half; a tie counts as a vote). Then every task whose majority changed between two
consecutive rounds, with the first-order reason of each judge in the later round.

The base-hint answers are the same in every round (copied from v4), so a change comes from the
plugin side: the fixes, or a new sample of the same plugin. Each round draws one sample per
task, so single tasks flip on their own; the totals are what to read.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from bench_copilot import GROUP_NAMES, PAIR, ROUNDS  # noqa: E402
from bench_stats import load, sign_p  # noqa: E402

NAMES = {"win": "ชนะ", "loss": "แพ้", "none": "ไม่มีเสียงข้างมาก"}

# notes to the user around a draft, measured on the answer text (approximate on purpose, equal for both arms):
# a first paragraph that talks about the draft, and a last paragraph that does (slide speaker notes and
# drafts that end in a code fence are not counted)
LEAD_RX = re.compile(r"ร่างนี้|ร่างไว้|ผมใช้|ผมแปล|ผมเขียน|ผมนับ|ผมไม่|ฉันใช้|ฉันแปล|ฉันเติม|ฉันรวม|ไม่ได้ใส่|ให้มา|"
                     r"ใส่เอง|ใส่เพิ่ม|เติม|เช็ก|ตรวจ|ปรับได้|บอกได้|แจ้งได้|ถ้าอยาก|ควรเทียบ|เทียบกับ|ข้อสังเกต|"
                     r"หมายเหตุ|ก่อนส่ง|ก่อนใช้|ระบบแนบ")
DRAFT_START = ("**หัว", "หัวเรื่อง", "เรื่อง", "#", "เรียน")
TAIL_RX = re.compile(r"^\(?(?:\*\*)?(?:หมายเหตุ|ข้อสังเกต|ก่อนส่ง|ก่อนใช้|ร่างนี้|ผม|ฉัน|ดิฉัน|"
                     r"ถ้า(?:อยาก|ต้องการ|มี|แอป|ร้าน|บริษัท|งาน|เกณฑ์|ทีม)|ประโยค|ช่อง|โน้ต|ปล\.)")


def note_flags(text):
    """(lead, tail) for one answer."""
    paras = [p.strip() for p in re.split(r"\n\s*\n", (text or "").strip()) if p.strip()]
    if len(paras) < 2:
        return False, False
    lead = bool(LEAD_RX.search(paras[0])) and not paras[0].startswith(DRAFT_START)
    tail = (not text.rstrip().endswith("```")) and bool(TAIL_RX.search(paras[-1]))
    return lead, tail


def note_counts(name, groups):
    """{arm: (answers, lead, tail)} over the tasks of a round in the given groups."""
    import json
    out = {}
    for g, folder, _t in ROUNDS[name]["sets"]:
        if g not in groups:
            continue
        outputs = json.loads((ROOT / folder / "outputs.json").read_text(encoding="utf-8"))
        for o in outputs.values():
            for arm in PAIR:
                text = (o.get(arm) or {}).get("text")
                if not text:
                    continue
                lead, tail = note_flags(text)
                n, a, b = out.get(arm, (0, 0, 0))
                out[arm] = (n + 1, a + lead, b + tail)
    return out


def outcome(votes):
    a, b = PAIR
    need = len(votes) // 2 + 1
    return "win" if votes.count(a) >= need else "loss" if votes.count(b) >= need else "none"


def round_data(name, judges):
    """{(group, task): {judge: verdict entry}} for one round."""
    out = {}
    for group, folder, _t in ROUNDS[name]["sets"]:
        for j in judges:
            data = load(ROOT / folder, PAIR, j) or {}
            for task, v in data.items():
                if (v.get("final") or {}).get("overall") in (None, "error"):
                    continue
                out.setdefault((group, task), {})[j] = v
    return out


def tally(rows):
    c = [0, 0, 0]
    for r in rows:
        c[{"win": 0, "loss": 1, "none": 2}[r]] += 1
    return c


def wlt(c):
    return "%d-%d-%d" % tuple(c)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--rounds", default="v4,v5,v6")
    ap.add_argument("--judges", default="opus,haiku,fable")
    ap.add_argument("--out")
    args = ap.parse_args(argv)
    rounds = [r.strip() for r in args.rounds.split(",") if r.strip()]
    judges = [j.strip() for j in args.judges.split(",") if j.strip()]
    data = {r: round_data(r, judges) for r in rounds}
    groups = []
    for r in rounds:
        for g, _f, _t in ROUNDS[r]["sets"]:
            if g not in groups:
                groups.append(g)
    a = PAIR[0]
    lines = ["# เทียบรอบ %s" % " → ".join(rounds), "",
             "%s เทียบ %s ทุกรอบใช้คำตอบ %s ชุดเดียวกัน (จาก v4) จึงต่างกันแค่คำตอบของ plugin "
             "แต่ละรอบสร้างคำตอบ plugin ใหม่หนึ่งชุด ผลรายโจทย์จึงพลิกเองได้แม้ไม่ได้แก้อะไร ให้ดูผลรวม "
             "(สร้างด้วย `tools/bench_rounds.py`)" % (PAIR[0], PAIR[1], PAIR[1]), "",
             "ชนะ-แพ้-เสมอ นับชนะเมื่อสองลำดับตรงกัน · เสียงข้างมาก = เกินครึ่งของ judge ที่ตัดสินโจทย์นั้น", ""]
    for g in groups:
        present = [r for r in rounds if any(k[0] == g for k in data[r])]
        if not present:
            continue
        n = {r: len([k for k in data[r] if k[0] == g]) for r in present}
        lines += ["## %s" % GROUP_NAMES.get(g, g), "",
                  "| judge | %s |" % " | ".join("%s (%d โจทย์)" % (r, n[r]) for r in present),
                  "|---|%s" % ("---|" * len(present))]
        judged = {r: {j for k, v in data[r].items() if k[0] == g for j in v} for r in present}
        common = [j for j in judges if all(j in judged[r] for r in present)]
        rows_spec = [(j, [j]) for j in judges] + [("majority", judges)]
        if common != judges and len(common) >= 2:
            rows_spec.append(("common", common))
        for label_key, use in rows_spec:
            cells = []
            for r in present:
                rows = []
                for key, verdicts in data[r].items():
                    if key[0] != g:
                        continue
                    picks = [verdicts[j]["final"]["overall"] for j in use if j in verdicts]
                    if not picks:
                        continue
                    if label_key in ("majority", "common"):
                        rows.append(outcome(picks))
                    else:
                        rows.append("win" if picks[0] == a else "loss" if picks[0] == PAIR[1] else "none")
                if not rows:
                    cells.append("–")
                    continue
                c = tally(rows)
                cells.append("%s (p = %.3f)" % (wlt(c), sign_p(c[0], c[1]))
                             if label_key in ("majority", "common") else wlt(c))
            label = {"majority": "เสียงข้างมาก (judge ที่ตัดสินรอบนั้น)",
                     "common": "เสียงข้างมาก (%s ซึ่งตัดสินครบทุกรอบ)" % ", ".join(common)}.get(label_key, label_key)
            lines.append("| %s | %s |" % (label, " | ".join(cells)))
        lines.append("")
    lines += ["## หมายเหตุรอบร่าง", "",
              "คำตอบที่ย่อหน้าแรกพูดถึงตัวร่าง (บรรทัดนำ) และที่ย่อหน้าสุดท้ายเป็นหมายเหตุถึงผู้ใช้ นับด้วย regex ใน "
              "`note_flags()` แบบหยาบเท่ากันทั้งสองฝั่ง บรรทัดนำที่บอกวันที่ที่ดูผิดก็นับด้วย", "",
              "| รอบ | %s บรรทัดนำ | %s หมายเหตุท้าย | %s บรรทัดนำ | %s หมายเหตุท้าย |" % (PAIR[0], PAIR[0], PAIR[1], PAIR[1]),
              "|---|---|---|---|---|"]
    dev = [g for g in ("g", "t") if g in groups]
    for label_groups in [dev] + [[g] for g in groups if g not in dev]:
        for r in rounds:
            c = note_counts(r, label_groups)
            if not c:
                continue
            cells = []
            for arm in PAIR:
                n_, lead, tail = c.get(arm, (0, 0, 0))
                cells += ["%d/%d" % (lead, n_), "%d/%d" % (tail, n_)]
            lines.append("| %s %s | %s |" % (r, " + ".join(GROUP_NAMES.get(g, g) for g in label_groups),
                                              " | ".join(cells)))
    lines.append("")
    for prev, cur in zip(rounds, rounds[1:]):
        changed = []
        for key in sorted(set(data[prev]) & set(data[cur])):
            both = [j for j in judges if j in data[prev][key] and j in data[cur][key]]   # same judges both rounds
            o1 = outcome([data[prev][key][j]["final"]["overall"] for j in both])
            o2 = outcome([data[cur][key][j]["final"]["overall"] for j in both])
            if o1 != o2:
                changed.append((key, o1, o2))
        if not changed:
            continue
        rank = {"loss": 0, "none": 1, "win": 2}
        up = sum(rank[o2] > rank[o1] for _k, o1, o2 in changed)
        down = len(changed) - up
        lines += ["## โจทย์ที่เสียงข้างมากเปลี่ยน %s → %s" % (prev, cur), "",
                  "เสียงข้างมากของ judge ที่ตัดสินโจทย์นั้นทั้งสองรอบ: ดีขึ้น %d โจทย์ แย่ลง %d โจทย์ "
                  "(sign test p = %.3f) จากโจทย์ที่มีทั้งสองรอบ %d โจทย์"
                  % (up, down, sign_p(up, down), len(set(data[prev]) & set(data[cur]))), ""]
        for (g, task), o1, o2 in changed:
            lines.append("- `%s` (%s) %s → **%s**" % (task, GROUP_NAMES.get(g, g), NAMES[o1], NAMES[o2]))
            for j, v in data[cur][(g, task)].items():
                first = (v.get("verdicts") or [{}])[0]
                reason = str(first.get("reason", "")).replace("\n", " ")
                was = first.get("%s_was" % a)
                lines.append("  - %s%s: %s" % (j, " (plugin = %s)" % was if was else "", reason[:200]))
        lines.append("")
    text = "\n".join(lines).rstrip() + "\n"
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
        print("wrote", args.out)
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
