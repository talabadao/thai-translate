#!/usr/bin/env python3
"""Collect judge reasons for one arm's losses (and ties) into a Markdown digest for review.

  python3 tools/bench_reasons.py --pair plugin-nocards,base-hint --judges opus,fable,haiku \
      --runs bench/results/2026-10-23-v2,bench/results/2026-10-23-v2-r2,… --out bench/results/reasons.md

For every task × run × judge where the first arm did not win overall, list the criterion
verdicts and both orders' reasons. Reasons are the judges' words; treat them as evidence to
weigh, not as facts.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import bench_stats


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pair", required=True)
    ap.add_argument("--runs", action="append", required=True)
    ap.add_argument("--judges", default="opus")
    ap.add_argument("--out", required=True)
    ap.add_argument("--include-ties", action="store_true")
    ap.add_argument("--criteria", default="", help="also list verdicts where these criteria were lost, e.g. register,terms")
    args = ap.parse_args()
    pair = tuple(args.pair.split(","))
    judges = [j for j in args.judges.split(",") if j]
    rows = {}
    for group in args.runs:
        for r, folder in enumerate([Path(f) for f in group.split(",") if f], 1):
            for j in judges:
                data = bench_stats.load(folder, pair, j) or {}
                for tid, v in data.items():
                    fin = v.get("final", {})
                    lost = fin.get("overall") == pair[1]
                    tie = fin.get("overall") == "tie"
                    crit_lost = any(fin.get(c) == pair[1] for c in args.criteria.split(",") if c)
                    if not (lost or (tie and args.include_ties) or crit_lost):
                        continue
                    rows.setdefault(tid, []).append((r, j, fin, ["(%s = %s) %s" % (pair[0], x.get(pair[0] + "_was", "?"), x.get("reason", ""))
                                                                  for x in v.get("verdicts", [])]))
    lines = ["# เหตุผลของ judge ในข้อที่ %s ไม่ชนะ %s" % pair, "",
             "judge: %s · เหตุผลเป็นคำของ judge ใช้เป็นหลักฐานประกอบ ไม่ใช่ข้อเท็จจริง · แต่ละเหตุผลบอกว่า "
             "ฝั่งแรกของคู่อยู่ตำแหน่ง A หรือ B ในรอบนั้น" % ", ".join(judges), ""]
    for tid in sorted(rows, key=lambda t: -len(rows[t])):
        lines += ["## %s (%d คำตัดสิน)" % (tid, len(rows[tid])), ""]
        for r, j, fin, reasons in sorted(rows[tid]):
            crit = " ".join("%s=%s" % (k, fin.get(k)) for k in ("overall", "natural", "register", "terms", "task"))
            lines.append("- รอบ %d · %s · %s" % (r, j, crit))
            for reason in reasons:
                lines.append("  - " + reason)
        lines.append("")
    Path(args.out).write_text("\n".join(lines), encoding="utf-8")
    print("wrote %s (%d tasks)" % (args.out, len(rows)))


if __name__ == "__main__":
    main()
