#!/usr/bin/env python3
"""Blind A/B bench: Claude Code with vs without thai-native, on real Thai workplace tasks.

  python3 tools/bench.py run    --out bench/results/2026-10-23 [--model M] [--jobs 4] [--only id,id]
  python3 tools/bench.py judge  --out bench/results/2026-10-23 [--judge-model M]
  python3 tools/bench.py report --out bench/results/2026-10-23

run    : each task in bench/tasks.json goes through `claude -p` twice: `base` (no plugin) and
         `plugin` (--plugin-dir <repo>), in a fresh empty directory, capturing the stream-json
         trace (skill use, tool calls, tokens) and the final answer.
judge  : pairwise blind judging by `claude -p`, each pair twice with A/B swapped. A win counts
         only when both orders agree; otherwise it is a tie (controls position bias).
report : writes report.md (win rate, lint density, token use, skill trigger rate).

Caveat: the judge is also Claude (self-preference and verbosity bias are known). Treat the
judge as a smoke test; human Thai raters are the real benchmark (see bench/README.md).
"""
import argparse
import concurrent.futures as cf
import json
import os
import random
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills" / "thai-writing" / "scripts"
sys.path.insert(0, str(SCRIPT))
import thai_native as tn  # noqa: E402

TASKS = ROOT / "bench" / "tasks.json"
ARMS = ("base", "plugin")


def load_tasks(only=None):
    tasks = json.loads(TASKS.read_text(encoding="utf-8"))["tasks"]
    if only:
        keep = set(only.split(","))
        tasks = [t for t in tasks if t["id"] in keep]
    return tasks


def claude_cmd(prompt, arm, model, max_turns):
    cmd = ["claude", "-p", prompt, "--output-format", "stream-json", "--verbose",
           "--max-turns", str(max_turns),
           "--allowedTools", "Skill", "Read", "Bash(python3:*)"]
    if model:
        cmd += ["--model", model]
    if arm == "plugin":
        cmd += ["--plugin-dir", str(ROOT)]
    return cmd


def parse_stream(lines):
    info = {"text": "", "skills": [], "reads": [], "bash": [], "usage": {}, "model": "", "cost_usd": None,
            "turns": None}
    for line in lines:
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            ev = json.loads(line)
        except Exception:
            continue
        if ev.get("type") == "system" and ev.get("model"):
            info["model"] = ev["model"]
        if ev.get("type") == "assistant":
            for block in (ev.get("message") or {}).get("content") or []:
                if block.get("type") == "tool_use":
                    name, inp = block.get("name"), block.get("input") or {}
                    if name == "Skill":
                        info["skills"].append(inp.get("skill") or inp.get("command") or json.dumps(inp))
                    elif name == "Read":
                        info["reads"].append(inp.get("file_path", ""))
                    elif name == "Bash":
                        info["bash"].append(inp.get("command", "")[:200])
        if ev.get("type") == "result":
            info["text"] = ev.get("result") or ""
            info["usage"] = ev.get("usage") or {}
            info["cost_usd"] = ev.get("total_cost_usd")
            info["turns"] = ev.get("num_turns")
    return info


def run_one(task, arm, out_dir, model, max_turns):
    raw_dir = out_dir / "raw" / arm
    raw_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="tn-bench-") as work:
        proc = subprocess.run(claude_cmd(task["prompt"], arm, model, max_turns), cwd=work,
                              capture_output=True, text=True, timeout=900)
    (raw_dir / (task["id"] + ".jsonl")).write_text(proc.stdout, encoding="utf-8")
    info = parse_stream(proc.stdout.splitlines())
    info["returncode"] = proc.returncode
    if proc.returncode and not info["text"]:
        info["error"] = proc.stderr[-500:]
    return task["id"], arm, info


def cmd_run(args):
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    tasks = load_tasks(args.only)
    results_path = out / "outputs.json"
    results = json.loads(results_path.read_text(encoding="utf-8")) if results_path.exists() else {}
    jobs = [(t, a) for t in tasks for a in ARMS if not (results.get(t["id"], {}).get(a, {}).get("text"))]
    print("running %d generations (%d tasks × %d arms, skipping done)" % (len(jobs), len(tasks), len(ARMS)))
    with cf.ThreadPoolExecutor(max_workers=args.jobs) as pool:
        futs = [pool.submit(run_one, t, a, out, args.model, args.max_turns) for t, a in jobs]
        for fut in cf.as_completed(futs):
            tid, arm, info = fut.result()
            results.setdefault(tid, {})[arm] = info
            results_path.write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")
            print("  %-26s %-6s %s skills=%s" % (tid, arm, "ok" if info["text"] else "FAILED", info["skills"]))
    return 0


JUDGE_PROMPT = """คุณเป็นบรรณาธิการภาษาไทยที่ทำงานในบริษัทเทคไทยมานาน ประเมินคำตอบสองแบบต่อคำขอเดียวกันแบบไม่รู้ว่าใครเขียน

คำขอของผู้ใช้:
<request>
{request}
</request>

<answer_A>
{a}
</answer_A>

<answer_B>
{b}
</answer_B>

ตัดสินเฉพาะสิ่งที่คนไทยในที่ทำงานจะสนใจ:
1. natural: อ่านเหมือนคนไทยเขียนเอง ไม่ใช่ภาษาแปลหรือภาษา AI (โครงประโยค, คำเชื่อม, คำแปลตรงตัว, buzzword)
2. register: ระดับภาษา คำเรียก คำลงท้าย เหมาะกับผู้อ่านและช่องทาง
3. terms: ศัพท์เทคนิคเขียนแบบที่ทีม dev ไทยใช้จริง
4. task: ทำตามคำขอครบ ข้อมูลถูกต้อง ไม่เติมสิ่งที่ไม่ได้ขอจนเกะกะ
ห้ามให้คะแนนเพิ่มเพราะยาวกว่า ใช้ format มากกว่า หรือมีคำแนะนำเสริมที่ไม่ได้ขอ

ตอบเป็น JSON บรรทัดเดียวเท่านั้น:
{{"natural":"A|B|tie","register":"A|B|tie","terms":"A|B|tie","task":"A|B|tie","overall":"A|B|tie","reason":"<เหตุผลภาษาไทยไม่เกิน 30 คำ>"}}"""


def judge_once(request, a, b, model):
    prompt = JUDGE_PROMPT.format(request=request, a=a, b=b)
    cmd = ["claude", "-p", prompt, "--output-format", "json", "--max-turns", "1", "--tools", ""]
    if model:
        cmd += ["--model", model]
    with tempfile.TemporaryDirectory(prefix="tn-judge-") as work:
        proc = subprocess.run(cmd, cwd=work, capture_output=True, text=True, timeout=600)
    try:
        text = json.loads(proc.stdout).get("result", "")
        m = re.search(r"\{.*\}", text, re.S)
        return json.loads(m.group(0))
    except Exception:
        return {"error": (proc.stdout or proc.stderr)[-300:]}


def judge_task(task, outputs, model, seed):
    base, plug = outputs["base"]["text"], outputs["plugin"]["text"]
    rnd = random.Random(seed)
    first_plugin_is_a = rnd.random() < 0.5
    verdicts = []
    for plugin_is_a in (first_plugin_is_a, not first_plugin_is_a):
        a, b = (plug, base) if plugin_is_a else (base, plug)
        v = judge_once(task["prompt"], a, b, model)
        mapped = {}
        for k, val in v.items():
            if val in ("A", "B"):
                mapped[k] = "plugin" if (val == "A") == plugin_is_a else "base"
            else:
                mapped[k] = val
        mapped["plugin_was"] = "A" if plugin_is_a else "B"
        verdicts.append(mapped)
    final = {}
    for k in ("natural", "register", "terms", "task", "overall"):
        x, y = verdicts[0].get(k), verdicts[1].get(k)
        final[k] = x if x == y and x in ("plugin", "base") else "tie"
    return task["id"], {"verdicts": verdicts, "final": final}


def cmd_judge(args):
    out = Path(args.out)
    outputs = json.loads((out / "outputs.json").read_text(encoding="utf-8"))
    tasks = [t for t in load_tasks(args.only) if t["id"] in outputs and
             outputs[t["id"]].get("base", {}).get("text") and outputs[t["id"]].get("plugin", {}).get("text")]
    path = out / "judgments.json"
    done = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    todo = [t for t in tasks if t["id"] not in done]
    print("judging %d tasks (2 orders each)" % len(todo))
    with cf.ThreadPoolExecutor(max_workers=args.jobs) as pool:
        futs = [pool.submit(judge_task, t, outputs[t["id"]], args.judge_model, i) for i, t in enumerate(todo)]
        for fut in cf.as_completed(futs):
            tid, res = fut.result()
            done[tid] = res
            path.write_text(json.dumps(done, ensure_ascii=False, indent=1), encoding="utf-8")
            print("  %-26s overall=%s" % (tid, res["final"]["overall"]))
    return 0


def lint_stats(text, genre):
    cfg, _, _ = tn.load_config()
    register = tn._effective_register(cfg, genre)
    findings, stats = tn.lint_text(text, cfg, register, genre)
    serious = sum(f.count for f in findings if f.severity in ("error", "warn"))
    return stats, serious


GENRE_MAP = {"jira": "jira", "slides": "slides", "email": "email", "code_review": "code-review",
             "chat": "chat", "translate": "translate", "docs": "docs", "ux": "ux", "announcement": "announcement"}


def total_tokens(usage):
    return sum(int(usage.get(k) or 0) for k in ("input_tokens", "cache_creation_input_tokens",
                                                 "cache_read_input_tokens", "output_tokens"))


def cmd_report(args):
    out = Path(args.out)
    outputs = json.loads((out / "outputs.json").read_text(encoding="utf-8"))
    judg_path = out / "judgments.json"
    judg = json.loads(judg_path.read_text(encoding="utf-8")) if judg_path.exists() else {}
    tasks = load_tasks()
    rows = []
    agg = {"plugin": 0, "base": 0, "tie": 0}
    crit = {k: {"plugin": 0, "base": 0, "tie": 0} for k in ("natural", "register", "terms", "task")}
    lint = {a: {"serious": 0, "chars": 0} for a in ARMS}
    toks = {a: [] for a in ARMS}
    out_toks = {a: [] for a in ARMS}
    cost = {a: 0.0 for a in ARMS}
    triggered = 0
    model = ""
    for t in tasks:
        o = outputs.get(t["id"])
        if not o or not all(o.get(a, {}).get("text") for a in ARMS):
            continue
        genre = GENRE_MAP.get(t["genre"], "")
        cells = [t["id"]]
        for a in ARMS:
            st, serious = lint_stats(o[a]["text"], genre)
            lint[a]["serious"] += serious
            lint[a]["chars"] += st["thai_chars"]
            toks[a].append(total_tokens(o[a].get("usage") or {}))
            out_toks[a].append(int((o[a].get("usage") or {}).get("output_tokens") or 0))
            cost[a] += float(o[a].get("cost_usd") or 0)
            cells.append(str(serious))
            model = model or o[a].get("model", "")
        if any("thai-writing" in s for s in o["plugin"].get("skills", [])):
            triggered += 1
        j = judg.get(t["id"], {}).get("final", {})
        overall = j.get("overall", "-")
        if overall in agg:
            agg[overall] += 1
        for k in crit:
            if j.get(k) in crit[k]:
                crit[k][j[k]] += 1
        cells.append(overall)
        rows.append(cells)
    n = len(rows)

    def per1k(a):
        return 1000.0 * lint[a]["serious"] / lint[a]["chars"] if lint[a]["chars"] else 0.0

    def avg(xs):
        return sum(xs) / len(xs) if xs else 0

    lines = ["# ผล bench: thai-native เทียบกับ Claude ปกติ", "",
             "- โจทย์: %d ข้อ จาก `bench/tasks.json` · model: `%s`" % (n, model or "default"),
             "- วิธี: `claude -p` ในโฟลเดอร์ว่าง แบบไม่มี plugin (base) และมี `--plugin-dir` (plugin)",
             "- judge: `claude -p` แบบ blind ตัดสินสองรอบสลับตำแหน่ง A/B นับชนะเมื่อสองรอบตรงกันเท่านั้น", "",
             "## สรุป", "",
             "| ตัวชี้วัด | base | plugin |", "|---|---|---|",
             "| judge เลือก (overall, สองลำดับตรงกัน) | %d | %d (เสมอ %d) |" % (agg["base"], agg["plugin"], agg["tie"]),
             "| lint error+warn ต่อ 1,000 ตัวอักษรไทย | %.1f | %.1f |" % (per1k("base"), per1k("plugin")),
             "| token รวมเฉลี่ยต่อโจทย์ (รวม system prompt/cache) | %s | %s |" % (format(int(avg(toks["base"])), ","), format(int(avg(toks["plugin"])), ",")),
             "| output token เฉลี่ย | %d | %d |" % (avg(out_toks["base"]), avg(out_toks["plugin"])),
             "| ค่าใช้จ่ายรวม (USD, ตามที่ CLI รายงาน) | %.2f | %.2f |" % (cost["base"], cost["plugin"]),
             "| skill `thai-writing` ทำงานเอง | – | %d/%d |" % (triggered, n), "",
             "### แยกตามเกณฑ์ (จำนวนโจทย์ที่ชนะ)", "",
             "| เกณฑ์ | base | plugin | เสมอ |", "|---|---|---|---|"]
    names = {"natural": "เป็นธรรมชาติ", "register": "ระดับภาษา", "terms": "ศัพท์เทคนิค", "task": "ทำตามโจทย์"}
    for k, v in crit.items():
        lines.append("| %s | %d | %d | %d |" % (names[k], v["base"], v["plugin"], v["tie"]))
    lines += ["", "## รายโจทย์", "", "| โจทย์ | lint base | lint plugin | judge |", "|---|---|---|---|"]
    lines += ["| %s |" % " | ".join(r) for r in rows]
    lines += ["", "> judge เป็น Claude เหมือนกัน มีอคติชอบงานตัวเองและข้อความยาวได้ ใช้ผลนี้เป็นสัญญาณเบื้องต้น",
              "> มาตรฐานจริงคือคนไทยตัดสินแบบ blind ดู `bench/README.md`", ""]
    (out / "report.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    return 0


def cmd_sheet(args):
    """Blind sheet for human raters: answers shuffled per task; key saved separately."""
    out = Path(args.out)
    outputs = json.loads((out / "outputs.json").read_text(encoding="utf-8"))
    rnd = random.Random(args.seed)
    key, lines = {}, ["# ให้คะแนนแบบ blind", "",
                      "อ่านคำขอ แล้วเลือกคำตอบที่ **คนไทยในทีมเทคจะเขียนเองมากกว่า** (ไม่ต้องสนใจความยาวหรือ format)",
                      "ใส่ 1, 2 หรือ = (พอ ๆ กัน) ในช่อง \"เลือก\" แล้วส่งไฟล์กลับ", ""]
    for t in load_tasks():
        o = outputs.get(t["id"])
        if not o or not all(o.get(a, {}).get("text") for a in ARMS):
            continue
        order = list(ARMS)
        rnd.shuffle(order)
        key[t["id"]] = order
        lines += ["---", "", "## %s" % t["id"], "", "**คำขอ:** " + t["prompt"], ""]
        for i, arm in enumerate(order, 1):
            body = "\n".join("> " + ln if ln.strip() else ">" for ln in o[arm]["text"].splitlines())
            lines += ["**คำตอบ %d**" % i, "", body, ""]
        lines += ["เลือก: ____  ·  เหตุผลสั้น ๆ: ____", ""]
    (out / "blind-sheet.md").write_text("\n".join(lines), encoding="utf-8")
    (out / "blind-key.json").write_text(json.dumps(key, indent=1), encoding="utf-8")
    print("wrote", out / "blind-sheet.md", "and blind-key.json (keep the key away from raters)")
    return 0


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--out", required=True)
    r.add_argument("--model", default="")
    r.add_argument("--jobs", type=int, default=4)
    r.add_argument("--max-turns", type=int, default=10)
    r.add_argument("--only", default="")
    r.set_defaults(func=cmd_run)
    j = sub.add_parser("judge")
    j.add_argument("--out", required=True)
    j.add_argument("--judge-model", default="")
    j.add_argument("--jobs", type=int, default=4)
    j.add_argument("--only", default="")
    j.set_defaults(func=cmd_judge)
    rp = sub.add_parser("report")
    rp.add_argument("--out", required=True)
    rp.set_defaults(func=cmd_report)
    sh = sub.add_parser("sheet")
    sh.add_argument("--out", required=True)
    sh.add_argument("--seed", type=int, default=2569)
    sh.set_defaults(func=cmd_sheet)
    args = p.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
