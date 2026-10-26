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
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from bench_copilot import GROUP_NAMES, PAIR, ROUNDS  # noqa: E402
from bench_stats import load, sign_p  # noqa: E402

NAMES = {"win": "ชนะ", "loss": "แพ้", "none": "ไม่มีเสียงข้างมาก"}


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
        for j in judges + ["majority"]:
            cells = []
            for r in present:
                rows = []
                for key, verdicts in data[r].items():
                    if key[0] != g:
                        continue
                    if j == "majority":
                        rows.append(outcome([v["final"]["overall"] for v in verdicts.values()]))
                    elif j in verdicts:
                        f = verdicts[j]["final"]["overall"]
                        rows.append("win" if f == a else "loss" if f == PAIR[1] else "none")
                if not rows:
                    cells.append("–")
                    continue
                c = tally(rows)
                cells.append("%s (p = %.3f)" % (wlt(c), sign_p(c[0], c[1])) if j == "majority" else wlt(c))
            label = "เสียงข้างมาก (%s)" % ", ".join(judges) if j == "majority" else j
            lines.append("| %s | %s |" % (label, " | ".join(cells)))
        lines.append("")
    for prev, cur in zip(rounds, rounds[1:]):
        changed = []
        for key in sorted(set(data[prev]) & set(data[cur])):
            o1 = outcome([v["final"]["overall"] for v in data[prev][key].values()])
            o2 = outcome([v["final"]["overall"] for v in data[cur][key].values()])
            if o1 != o2:
                changed.append((key, o1, o2))
        if not changed:
            continue
        lines += ["## โจทย์ที่เสียงข้างมากเปลี่ยน %s → %s" % (prev, cur), ""]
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
