#!/usr/bin/env python3
"""Pool repeated bench runs and several judges into one stability report.

  python3 tools/bench_stats.py --pair plugin-nocards,base-hint \
      --runs bench/results/2026-10-23-v2,bench/results/2026-10-23-v2-r2,bench/results/2026-10-23-v2-r3 \
      --runs bench/results/terms-2026-10-23-v2,bench/results/terms-2026-10-23-v2-r2,bench/results/terms-2026-10-23-v2-r3 \
      --judges opus,haiku,sonnet --out bench/results/k3-2026-10-23.md

Each --runs group is one task set; the folders in a group are repeated generations (r1, r2, …).
The unit of analysis is the task (docs/research/10 §2.1): repeated runs of one task are averaged
before testing, so a task that flips between runs counts as weak evidence, not as two votes.
Judgments come from judgments-A-vs-B.json (default judge, opus) or judgments-A-vs-B@MODEL.json.
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def sign_p(w, l):
    n = w + l
    if not n:
        return 1.0
    return min(1.0, 2 * sum(comb(n, i) for i in range(0, min(w, l) + 1)) / 2.0 ** n)


def load(folder: Path, pair, judge):
    a, b = pair
    names = ["judgments-%s-vs-%s@%s.json" % (a, b, judge)]
    if judge == "opus":
        names.insert(0, "judgments-%s-vs-%s.json" % (a, b))
        if (a, b) == ("plugin", "base"):
            names.insert(0, "judgments.json")
    for n in names:
        p = folder / n
        if p.is_file():
            data = json.loads(p.read_text(encoding="utf-8"))
            if judge == "opus" and n != names[-1] and data and \
                    next(iter(data.values())).get("judge", "opus") not in ("opus", "claude-opus-5-5"):
                continue  # an unsuffixed file written by another judge
            return data
    return None


def score(verdict, pair):
    return {pair[0]: 1, pair[1]: -1}.get(verdict, 0)


def kappa(x, y):
    """Cohen's kappa for two raters over the same items (labels: a / b / tie)."""
    n = len(x)
    if not n:
        return float("nan")
    po = sum(1 for i in range(n) if x[i] == y[i]) / float(n)
    labels = set(x) | set(y)
    pe = sum((x.count(c) / float(n)) * (y.count(c) / float(n)) for c in labels)
    return (po - pe) / (1 - pe) if pe < 1 else 1.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pair", required=True)
    ap.add_argument("--runs", action="append", required=True, help="comma list of run folders of one task set")
    ap.add_argument("--judges", default="opus,haiku")
    ap.add_argument("--out", required=True)
    ap.add_argument("--seed", type=int, default=2569)
    args = ap.parse_args()
    pair = tuple(args.pair.split(","))
    judges = [j for j in args.judges.split(",") if j]
    # verdict[(task, run, judge)] = final overall
    verdict, criteria, position = {}, {}, {}
    tasks = []
    for group in args.runs:
        folders = [Path(f) for f in group.split(",") if f]
        for r, folder in enumerate(folders, 1):
            for j in judges:
                data = load(folder, pair, j)
                if not data:
                    continue
                for tid, v in data.items():
                    key = re.sub(r"(-v\d+)?(-r\d+)?$", "", folder.name) + ":" + tid   # one task across repeats
                    if key not in tasks:
                        tasks.append(key)
                    fin = v["final"]
                    if fin.get("overall") == "error":
                        continue
                    verdict[(key, r, j)] = fin["overall"]
                    for c in ("natural", "register", "terms", "task"):
                        criteria[(key, r, j, c)] = fin.get(c, "tie")
                    vs = v.get("verdicts") or []
                    if len(vs) == 2:
                        position[(key, r, j)] = vs[0].get("overall") == vs[1].get("overall")
    runs = sorted({k[1] for k in verdict})
    a, b = pair
    lines = ["# ความนิ่งของผล: %s เทียบ %s" % (a, b), "",
             "- โจทย์ %d ข้อ · รันซ้ำ %d รอบ · judge: %s" % (len(tasks), len(runs), ", ".join(judges)),
             "- หน่วยวิเคราะห์คือโจทย์: เฉลี่ยผลทุกรอบของโจทย์เดียวกันก่อน (ชนะ +1 แพ้ −1 เสมอ 0) แล้วนับว่าโจทย์เอียงไปทางไหน", ""]

    lines += ["## แยกตาม judge", "",
              "| judge | คำตัดสินทั้งหมด (ชนะ-แพ้-เสมอ) | โจทย์ที่เอียงไปทาง %s / %s / เท่ากัน | sign test (ระดับโจทย์) | ตัดสินตรงกันสองลำดับ |" % (a, b),
              "|---|---|---|---|---|"]
    task_scores = {}
    for j in judges:
        vals = [(k, v) for k, v in verdict.items() if k[2] == j]
        if not vals:
            continue
        w = sum(1 for _, v in vals if v == a)
        l = sum(1 for _, v in vals if v == b)
        t = len(vals) - w - l
        per_task = {}
        for (task, _r, _j), v in vals:
            per_task.setdefault(task, []).append(score(v, pair))
        means = {task: sum(s) / float(len(s)) for task, s in per_task.items()}
        task_scores[j] = means
        tw = sum(1 for m in means.values() if m > 0)
        tl = sum(1 for m in means.values() if m < 0)
        te = len(means) - tw - tl
        pos = [v for k, v in position.items() if k[2] == j]
        lines.append("| %s | %d-%d-%d | %d / %d / %d | p = %.3f | %.0f%% |" % (
            j, w, l, t, tw, tl, te, sign_p(tw, tl), 100.0 * sum(pos) / len(pos) if pos else 0))

    # bootstrap over tasks, primary judge
    prim = judges[0]
    if prim in task_scores:
        rnd = random.Random(args.seed)
        ms = list(task_scores[prim].values())
        boots = []
        for _ in range(4000):
            sample = [rnd.choice(ms) for _ in ms]
            boots.append(sum(sample) / len(sample))
        boots.sort()
        mean = sum(ms) / len(ms)
        lines += ["", "คะแนนเฉลี่ยต่อโจทย์ตาม %s (−1 = แพ้ทุกรอบ, +1 = ชนะทุกรอบ): **%+.2f** · 95%% bootstrap CI %+.2f ถึง %+.2f" % (
            prim, mean, boots[int(0.025 * len(boots))], boots[int(0.975 * len(boots))])]

    # stability across runs
    lines += ["", "## ความนิ่งระหว่างรอบ (judge %s)" % prim, ""]
    flips = same = 0
    for task in tasks:
        vs = [verdict.get((task, r, prim)) for r in runs]
        vs = [v for v in vs if v]
        if len(vs) < 2:
            continue
        if len(set(vs)) == 1:
            same += 1
        if a in vs and b in vs:
            flips += 1
    lines.append("- โจทย์ที่ผลเหมือนกันทุกรอบ %d จาก %d · โจทย์ที่มีทั้งชนะและแพ้ในรอบต่าง ๆ %d" % (
        same, len([t for t in tasks if sum(1 for r in runs if (t, r, prim) in verdict) >= 2]), flips))
    for r in runs:
        vals = [v for k, v in verdict.items() if k[1] == r and k[2] == prim]
        if vals:
            lines.append("- รอบ %d: ชนะ %d แพ้ %d เสมอ %d" % (r, vals.count(a), vals.count(b), len(vals) - vals.count(a) - vals.count(b)))

    # judge agreement
    lines += ["", "## judge เห็นตรงกันแค่ไหน", "", "| คู่ judge | ตรงกัน | Cohen's kappa | จำนวนคู่ |", "|---|---|---|---|"]
    for i, j1 in enumerate(judges):
        for j2 in judges[i + 1:]:
            keys = [(t, r) for (t, r, j) in verdict if j == j1 and (t, r, j2) in verdict]
            x = [verdict[(t, r, j1)] for t, r in keys]
            y = [verdict[(t, r, j2)] for t, r in keys]
            if keys:
                agree = sum(1 for p, q in zip(x, y) if p == q) / float(len(keys))
                lines.append("| %s – %s | %.0f%% | %.2f | %d |" % (j1, j2, 100 * agree, kappa(x, y), len(keys)))

    # majority panel where all judges exist
    panel = {}
    for (t, r, j), v in verdict.items():
        panel.setdefault((t, r), {})[j] = v
    full = {k: v for k, v in panel.items() if len(v) == len(judges)}
    if full and len(judges) > 1:
        maj = []
        for k, v in full.items():
            votes = list(v.values())
            top = max(set(votes), key=votes.count)
            maj.append(top if votes.count(top) > len(votes) / 2.0 else "tie")
        lines += ["", "เสียงข้างมากของ judge ทุกตัว (%d คำตัดสินที่มีครบทุก judge): ชนะ %d แพ้ %d เสมอ %d" % (
            len(maj), maj.count(a), maj.count(b), len(maj) - maj.count(a) - maj.count(b))]

    # criteria, primary judge
    lines += ["", "## แยกตามเกณฑ์ (judge %s ทุกรอบรวมกัน)" % prim, "", "| เกณฑ์ | ชนะ | แพ้ | เสมอ |", "|---|---|---|---|"]
    for c, label in (("natural", "เป็นธรรมชาติ"), ("register", "ระดับภาษา"), ("terms", "ศัพท์เทคนิค"), ("task", "ทำตามโจทย์")):
        vals = [v for k, v in criteria.items() if k[2] == prim and k[3] == c]
        lines.append("| %s | %d | %d | %d |" % (label, vals.count(a), vals.count(b), len(vals) - vals.count(a) - vals.count(b)))

    # task list, primary judge
    lines += ["", "## รายโจทย์ (%s, รอบ %s)" % (prim, " / ".join(str(r) for r in runs)), "", "| โจทย์ | ผลแต่ละรอบ | เฉลี่ย |", "|---|---|---|"]
    sym = {a: "ชนะ", b: "แพ้", "tie": "เสมอ"}
    for task in tasks:
        vs = [verdict.get((task, r, prim)) for r in runs]
        if any(vs):
            m = task_scores.get(prim, {}).get(task, 0)
            lines.append("| %s | %s | %+.2f |" % (task, " / ".join(sym.get(v, "–") for v in vs), m))
    Path(args.out).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[:30]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
