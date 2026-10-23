#!/usr/bin/env python3
"""Blind A/B bench: Claude Code with vs without thai-native, on real Thai workplace tasks.

  python3 tools/bench.py run    --out bench/results/2026-10-23 [--model M] [--jobs 4] [--only id,id]
  python3 tools/bench.py judge  --out bench/results/2026-10-23 [--judge-model M]
  python3 tools/bench.py report --out bench/results/2026-10-23

Term bench (3 arms, measures the glossary itself):
  python3 tools/bench.py run   --tasks bench/tasks-terms.json --arms base,plugin,plugin-noglossary --out bench/results/terms-2026-10-23
  python3 tools/bench.py judge --tasks bench/tasks-terms.json --pair plugin,base --out …
  python3 tools/bench.py judge --tasks bench/tasks-terms.json --pair plugin,plugin-noglossary --out …
  python3 tools/bench.py terms-report --tasks bench/tasks-terms.json --out …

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
KNOWN_ARMS = ("base", "base-hint", "plugin", "plugin-krap", "plugin-noglossary", "plugin-nocards", "plugin-cards",
              "plugin-randcards")
# control arm: plain Claude plus one line of style instruction (does the plugin beat a simple prompt?)
BASE_HINT = ("When you write Thai, write natural, concise Thai the way Thai tech teams write it, "
             "not translated-sounding Thai.")
_TASKS_PATH = [TASKS]
# Tools a bench run may use: Claude Code's own file and shell tools only. Without this a nested
# `claude -p` inherits whatever the host session has (MCP servers, browser, remote-session tools
# that send files to a user or read a claude.ai project), which leaks side effects out of the bench
# and lets answers depend on context the task does not give.
BENCH_TOOLS = "Skill,Read,Bash,Write,Edit,Glob,Grep"
ISOLATE = ["--strict-mcp-config", "--no-chrome"]


def load_tasks(only=None):
    tasks = json.loads(_TASKS_PATH[0].read_text(encoding="utf-8"))["tasks"]
    if only:
        keep = set(only.split(","))
        tasks = [t for t in tasks if t["id"] in keep]
    return tasks


def claude_cmd(prompt, arm, model, max_turns):
    cmd = ["claude", "-p", prompt, "--output-format", "stream-json", "--verbose",
           "--max-turns", str(max_turns),
           "--tools", BENCH_TOOLS, "--allowedTools", "Skill", "Read", "Bash(python3:*)"] + ISOLATE
    if model:
        cmd += ["--model", model]
    if arm.startswith("plugin"):
        cmd += ["--plugin-dir", str(ROOT)]
    if arm == "base-hint":
        cmd += ["--append-system-prompt", BASE_HINT]
    return cmd


def noglossary_assets(out_dir):
    """Copy of assets/ with an empty glossary (header only): ablation arm without the term data."""
    import shutil
    dest = out_dir / "_assets-noglossary"
    if not dest.exists():
        shutil.copytree(ROOT / "skills" / "thai-writing" / "assets", dest)
        header = (dest / "glossary.csv").read_text(encoding="utf-8").splitlines()[0]
        (dest / "glossary.csv").write_text(header + "\n", encoding="utf-8")
    return dest


def arm_env(arm, out_dir):
    env = dict(os.environ)
    # `claude -p` cannot answer the first-use settings question; settings not given below stay at
    # their defaults, as for a user who answered "use the defaults"
    env["THAI_NATIVE_SETUP_PROMPT"] = "off"
    if arm == "plugin-noglossary":
        env["THAI_NATIVE_DATA_DIR"] = str(noglossary_assets(out_dir))
    if arm == "plugin-nocards":      # pull only: no cards pushed by the prompt hook (default since 0.2.0)
        env["THAI_NATIVE_PROMPT_CARDS"] = "off"
    if arm == "plugin-krap":         # an installed plugin whose user answered "ครับ" at install time
        env["THAI_NATIVE_PARTICLE"] = "krap"
    if arm == "plugin-cards":        # push: prompt hook adds genre/register/translation cards
        env["THAI_NATIVE_PROMPT_CARDS"] = "on"
    if arm == "plugin-randcards":    # control: same budget of random cards
        env["THAI_NATIVE_PROMPT_CARDS"] = "on"
        env["THAI_NATIVE_CARDS_RANDOM"] = "1"
    return env


def portable(text: str) -> str:
    """Repo-relative paths, ~ for home and <tmp> for temp dirs, so results hold no local paths."""
    text = text.replace(str(ROOT) + "/", "").replace(str(ROOT), ".")
    text = re.sub(r"/tmp/[\w.-]+(?:/[\w.-]+)*", "<tmp>", text)
    return text.replace(str(Path.home()), "~")


def parse_stream(lines):
    info = {"text": "", "skills": [], "reads": [], "bash": [], "usage": {}, "model": "", "cost_usd": None,
            "turns": None}
    files = {}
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
                        info["reads"].append(portable(inp.get("file_path", "")))
                    elif name == "Bash":
                        info["bash"].append(portable(inp.get("command", ""))[:200])
                    elif name == "Write" and inp.get("file_path"):
                        files[inp["file_path"]] = inp.get("content") or ""
                    elif name == "Edit" and inp.get("file_path") in files:
                        old, new = inp.get("old_string") or "", inp.get("new_string") or ""
                        body = files[inp["file_path"]]
                        if old and old in body:
                            replace_all = str(inp.get("replace_all")).lower() == "true"
                            files[inp["file_path"]] = body.replace(old, new) if replace_all else body.replace(old, new, 1)
        if ev.get("type") == "result":
            info["text"] = ev.get("result") or ""
            info["usage"] = ev.get("usage") or {}
            info["cost_usd"] = ev.get("total_cost_usd")
            info["turns"] = ev.get("num_turns")
    return with_files(info, files)


def with_files(info, files):
    """Long deliverables sometimes go to a file and the final message only describes it. The user
    gets both, so the judged answer is the file(s) Claude wrote (with its later edits applied)
    followed by the final message. When the message already carries the document, the file was a
    working copy and the message alone is the answer."""
    docs = [(path, body) for path, body in files.items() if body.strip()]
    thai = lambda t: len(re.findall("[\u0e00-\u0e7f]", t))
    if docs and thai(info["text"]) >= 0.6 * sum(thai(body) for _, body in docs):
        docs = []    # a working copy (e.g. written to run lint on); the deliverable is in the message
    if docs:
        info["files"] = [path for path, _ in docs]
        info["text"] = "\n\n".join(["<file %s>\n%s\n</file>" % (Path(path).name, body) for path, body in docs]
                                    + [info["text"]])
    return info


def run_one(task, arm, out_dir, model, max_turns):
    raw_dir = out_dir / "raw" / arm
    raw_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="tn-bench-") as work:
        proc = subprocess.run(claude_cmd(task["prompt"], arm, model, max_turns), cwd=work,
                              capture_output=True, text=True, timeout=900, env=arm_env(arm, out_dir))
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
    arms = [a for a in args.arms.split(",") if a]
    for a in arms:
        if a not in KNOWN_ARMS:
            raise SystemExit("unknown arm %r (known: %s)" % (a, ", ".join(KNOWN_ARMS)))
    results_path = out / "outputs.json"
    results = json.loads(results_path.read_text(encoding="utf-8")) if results_path.exists() else {}
    jobs = [(t, a) for t in tasks for a in arms if not (results.get(t["id"], {}).get(a, {}).get("text"))]
    print("running %d generations (%d tasks × %d arms, skipping done)" % (len(jobs), len(tasks), len(arms)))
    with cf.ThreadPoolExecutor(max_workers=args.jobs) as pool:
        futs = [pool.submit(run_one, t, a, out, args.model, args.max_turns) for t, a in jobs]
        for fut in cf.as_completed(futs):
            tid, arm, info = fut.result()
            results.setdefault(tid, {})[arm] = info
            results_path.write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")
            print("  %-26s %-17s %s skills=%s" % (tid, arm, "ok" if info["text"] else "FAILED", info["skills"]))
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
3. terms: ศัพท์เทคนิคเหมาะกับผู้อ่าน (ผู้อ่านเป็น dev: เขียนแบบที่ทีม dev ไทยพูดจริง ไม่แปลศัพท์ที่ทีมพูดเป็นอังกฤษ · ผู้อ่านไม่ใช่สายเทค ผู้บริหาร ลูกค้า: แปลหรืออธิบายให้เข้าใจ) และเขียนคำเดียวกันแบบเดียวกันทั้งข้อความ
4. task: ทำตามคำขอครบ ข้อมูลถูกต้อง ไม่เติมสิ่งที่ไม่ได้ขอจนเกะกะ
ห้ามให้คะแนนเพิ่มเพราะยาวกว่า ใช้ format มากกว่า หรือมีคำแนะนำเสริมที่ไม่ได้ขอ

ตอบเป็น JSON บรรทัดเดียวเท่านั้น:
{{"natural":"A|B|tie","register":"A|B|tie","terms":"A|B|tie","task":"A|B|tie","overall":"A|B|tie","reason":"<เหตุผลภาษาไทยไม่เกิน 30 คำ>"}}"""


def judge_once(request, a, b, model, attempts=5):
    """One judge call, retried with backoff on failures (rate/usage limits, bad JSON).
    Returns {"error": …} only after every attempt failed; errors are never counted as ties."""
    import time
    prompt = JUDGE_PROMPT.format(request=request, a=a, b=b)
    cmd = ["claude", "-p", prompt, "--output-format", "json", "--max-turns", "1", "--tools", ""] + ISOLATE
    if model:
        cmd += ["--model", model]
    last = ""
    for attempt in range(attempts):
        with tempfile.TemporaryDirectory(prefix="tn-judge-") as work:
            proc = subprocess.run(cmd, cwd=work, capture_output=True, text=True, timeout=600)
        try:
            data = json.loads(proc.stdout)
            if data.get("is_error"):
                raise ValueError(str(data.get("result"))[:200])
            m = re.search(r"\{.*\}", data.get("result", ""), re.S)
            verdict = json.loads(m.group(0))
            if verdict.get("overall") in ("A", "B", "tie"):
                verdict["_cost_usd"] = data.get("total_cost_usd")
                return verdict
            raise ValueError("no overall verdict")
        except Exception as exc:
            last = "%s | %s" % (exc, (proc.stdout or proc.stderr)[-200:])
            time.sleep(min(300, 30 * (2 ** attempt)))
    return {"error": last[-300:]}


def judge_task(task, outputs, model, seed, pair=("plugin", "base")):
    first, second = pair
    t1, t2 = outputs[first]["text"], outputs[second]["text"]
    rnd = random.Random(seed)
    first_is_a0 = rnd.random() < 0.5
    verdicts = []
    for first_is_a in (first_is_a0, not first_is_a0):
        a, b = (t1, t2) if first_is_a else (t2, t1)
        v = judge_once(task["prompt"], a, b, model)
        mapped = {}
        for k, val in v.items():
            if val in ("A", "B"):
                mapped[k] = first if (val == "A") == first_is_a else second
            else:
                mapped[k] = val
        mapped["%s_was" % first] = "A" if first_is_a else "B"
        verdicts.append(mapped)
    final = {}
    failed = any("error" in v for v in verdicts)
    for k in ("natural", "register", "terms", "task", "overall"):
        x, y = verdicts[0].get(k), verdicts[1].get(k)
        final[k] = "error" if failed else (x if x == y and x in pair else "tie")
    return task["id"], {"verdicts": verdicts, "final": final, "pair": list(pair), "judge": model or "cli-default"}


DEFAULT_JUDGE = "opus"


def judgments_path(out, pair, judge_model=None):
    """judgments.json (plugin vs base) or judgments-A-vs-B.json for the default judge;
    a second judge gets its own file: judgments-A-vs-B@haiku.json."""
    suffix = "" if (not judge_model or judge_model == DEFAULT_JUDGE) else "@" + judge_model
    if tuple(pair) == ("plugin", "base") and not suffix:
        return out / "judgments.json"
    return out / ("judgments-%s-vs-%s%s.json" % (pair[0], pair[1], suffix))


def cmd_judge(args):
    out = Path(args.out)
    outputs = json.loads((out / "outputs.json").read_text(encoding="utf-8"))
    pair = tuple(args.pair.split(","))
    tasks = [t for t in load_tasks(args.only) if t["id"] in outputs and
             all(outputs[t["id"]].get(a, {}).get("text") for a in pair)]
    path = judgments_path(out, pair, args.judge_model)
    done = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}

    def needs_judging(tid):
        res = done.get(tid)
        return res is None or any("error" in v or "overall" not in v for v in res.get("verdicts", []))

    todo = [t for t in tasks if needs_judging(t["id"])]
    print("judging %d tasks (2 orders each)" % len(todo))
    with cf.ThreadPoolExecutor(max_workers=args.jobs) as pool:
        futs = [pool.submit(judge_task, t, outputs[t["id"]], args.judge_model, i, pair)
                for i, t in enumerate(todo)]
        for fut in cf.as_completed(futs):
            tid, res = fut.result()
            done[tid] = res
            path.write_text(json.dumps(done, ensure_ascii=False, indent=1), encoding="utf-8")
            print("  %-26s overall=%s" % (tid, res["final"]["overall"]))
    return 0


def lint_stats(text, genre):
    """Lint the answer as the reader gets it: a draft in a ```text block is prose and counts
    (bench 0.2.2: a quarter of one arm's Thai sat in such blocks and lint skipped it)."""
    cfg, _, _ = tn.load_config()
    register = tn._effective_register(cfg, genre)
    findings, stats = tn.lint_text(tn.unwrap_prose_fences(text), cfg, register, genre)
    serious = sum(f.count for f in findings if f.severity in ("error", "warn"))
    return stats, serious


GENRE_MAP = {"jira": "jira", "slides": "slides", "email": "email", "code_review": "code-review",
             "chat": "chat", "translate": "translate", "docs": "docs", "ux": "ux", "announcement": "announcement"}
for _g in (tn.load_presets().get("genres") or {}):   # task genres that are preset keys lint as themselves
    GENRE_MAP.setdefault(_g, _g)


def total_tokens(usage):
    return sum(int(usage.get(k) or 0) for k in ("input_tokens", "cache_creation_input_tokens",
                                                 "cache_read_input_tokens", "output_tokens"))


def sign_test_p(wins, losses):
    """Exact two-sided binomial sign test on decisive pairs (ties excluded)."""
    from math import comb
    n = wins + losses
    if n == 0:
        return 1.0
    k = min(wins, losses)
    tail = sum(comb(n, i) for i in range(0, k + 1)) / 2.0 ** n
    return min(1.0, 2 * tail)


def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5) / den
    return (max(0.0, centre - half), min(1.0, centre + half))


def pair_stats(judg, first, second, outputs):
    """Win/loss/tie/error counts, sign test, Wilson CI, position consistency, length effect."""
    c = {first: 0, second: 0, "tie": 0, "error": 0}
    consistent = decided_pairs = 0
    shorter_wins = 0
    length_ratios = []
    for tid, res in judg.items():
        fin = res["final"].get("overall", "error")
        c[fin] = c.get(fin, 0) + 1
        vs = res.get("verdicts", [])
        if len(vs) == 2 and all("overall" in v for v in vs):
            decided_pairs += 1
            consistent += int(vs[0]["overall"] == vs[1]["overall"])
        o = outputs.get(tid, {})
        if o.get(first, {}).get("text") and o.get(second, {}).get("text"):
            l1, l2 = len(o[first]["text"]), len(o[second]["text"])
            length_ratios.append(l1 / max(1, l2))
            if fin == first and l1 < l2:
                shorter_wins += 1
    w, l = c[first], c[second]
    lo, hi = wilson(w, w + l)
    return {"counts": c, "p": sign_test_p(w, l), "ci": (lo, hi),
            "position_consistency": (consistent / decided_pairs) if decided_pairs else 0.0,
            "median_length_ratio": sorted(length_ratios)[len(length_ratios) // 2] if length_ratios else 1.0,
            "wins_when_shorter": shorter_wins}


def stats_lines(st, first, second, names=None):
    names = names or {}
    a, b = names.get(first, first), names.get(second, second)
    c = st["counts"]
    return ["- %s ชนะ %d · %s ชนะ %d · เสมอ %d · judge ล้มเหลว %d" % (a, c[first], b, c[second], c["tie"], c["error"]),
            "- sign test (นับเฉพาะข้อที่มีผู้ชนะ): p = %.3f · สัดส่วนชนะ %s 95%% CI %.0f–%.0f%%"
            % (st["p"], a, 100 * st["ci"][0], 100 * st["ci"][1]),
            "- judge ตัดสินตรงกันทั้งสองลำดับ %.0f%% · ความยาวคำตอบ %s/%s (มัธยฐาน) %.2f · ชนะทั้งที่สั้นกว่า %d ข้อ"
            % (100 * st["position_consistency"], a, b, st["median_length_ratio"], st["wins_when_shorter"])]


def cmd_report(args):
    out = Path(args.out)
    outputs = json.loads((out / "outputs.json").read_text(encoding="utf-8"))
    judg_path = out / "judgments.json"
    judg = json.loads(judg_path.read_text(encoding="utf-8")) if judg_path.exists() else {}
    tasks = load_tasks()
    rows = []
    agg = {"plugin": 0, "base": 0, "tie": 0, "error": 0}
    crit = {k: {"plugin": 0, "base": 0, "tie": 0, "error": 0} for k in ("natural", "register", "terms", "task")}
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
             "| judge เลือก (overall, สองลำดับตรงกัน) | %d | %d (เสมอ %d, judge ล้มเหลว %d) |" % (agg["base"], agg["plugin"], agg["tie"], agg["error"]),
             "| lint error+warn ต่อ 1,000 ตัวอักษรไทย | %.1f | %.1f |" % (per1k("base"), per1k("plugin")),
             "| token รวมเฉลี่ยต่อโจทย์ (รวม system prompt/cache) | %s | %s |" % (format(int(avg(toks["base"])), ","), format(int(avg(toks["plugin"])), ",")),
             "| output token เฉลี่ย | %d | %d |" % (avg(out_toks["base"]), avg(out_toks["plugin"])),
             "| ค่าใช้จ่ายรวม (USD, ตามที่ CLI รายงาน) | %.2f | %.2f |" % (cost["base"], cost["plugin"]),
             "| skill `thai-writing` ทำงานเอง | – | %d/%d |" % (triggered, n), "",
             "### สถิติ", ""] + (stats_lines(pair_stats(judg, "plugin", "base", outputs), "plugin", "base") if judg else []) + ["",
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


def term_check(task, text, rows):
    """How the answer writes the glossary terms that appear in the prompt, under the task's register.
    Only concepts the answer actually mentions (English form or any known Thai form) are scored.
    match: the glossary's rendering appears · over: a keep_en term was translated · avoid: a listed
    wrong rendering appears. Strict and approximate (synonyms count as misses) but equal for all arms."""
    reg = task.get("register", "team")
    cfg = json.loads(json.dumps(tn.DEFAULTS))
    found = tn.find_terms(task["prompt"], rows, include_thai=False)
    res = {"terms": 0, "match": 0, "over": 0, "avoid": 0, "unmentioned": 0, "missed": []}
    low = text.lower()
    for r in found:
        policy, _ = tn.resolve_term(r, reg, cfg)
        names = [r["term"]] + tn._split_multi(r.get("aliases", ""))
        has_en = any(re.search(r"(?<![A-Za-z0-9_])" + re.escape(n.lower()) + r"(?![A-Za-z0-9_])", low) for n in names)
        th, tl = r.get("th", ""), r.get("translit", "")
        thai_forms = [x for x in [th, tl, r.get("th_official", "")] + tn._split_multi(r.get("avoid", "")) if x]
        if not has_en and not any(x in text for x in thai_forms):
            res["unmentioned"] += 1          # the answer doesn't talk about this concept at all
            continue
        if policy == "keep_en":
            ok = has_en
        elif policy == "translit":
            ok = bool(tl) and tl in text
        elif policy == "th_en":
            ok = bool(th) and th in text and has_en
        else:
            ok = bool(th) and th in text
        res["terms"] += 1
        res["match"] += int(ok)
        if not ok:
            res["missed"].append("%s[%s]" % (r["term"], policy))
        if policy == "keep_en" and not has_en and any(x and x in text for x in (th, r.get("th_official", ""))):
            res["over"] += 1
        res["avoid"] += sum(1 for bad in tn._split_multi(r.get("avoid", "")) if bad and bad in text)
    return res


ARM_NAMES = {"base": "ไม่มี plugin", "base-hint": "ไม่มี plugin + คำสั่งหนึ่งบรรทัด",
             "plugin": "plugin เต็ม", "plugin-noglossary": "plugin ไม่มีคลังคำ",
             "plugin-krap": "plugin ตั้งค่า ครับ", "plugin-nocards": "plugin ไม่ดันการ์ด", "plugin-cards": "plugin ดันการ์ด",
             "plugin-randcards": "plugin การ์ดสุ่ม"}


def cmd_terms_report(args):
    out = Path(args.out)
    outputs = json.loads((out / "outputs.json").read_text(encoding="utf-8"))
    tasks = load_tasks()
    rows = tn.load_glossary(merge_overlays=False)
    arms = [a for a in KNOWN_ARMS if any(a in o for o in outputs.values())]
    agg = {a: {"terms": 0, "match": 0, "over": 0, "avoid": 0, "lint": 0, "chars": 0, "cost": 0.0,
               "tokens": [], "skill": 0, "bash": 0, "n": 0} for a in arms}
    per_task = []
    for t in tasks:
        o = outputs.get(t["id"])
        if not o or not all(o.get(a, {}).get("text") for a in arms):
            continue
        cells = [t["id"], t.get("register", "team")]
        for a in arms:
            res = term_check(t, o[a]["text"], rows)
            st, serious = lint_stats(o[a]["text"], GENRE_MAP.get(t["genre"], ""))
            g = agg[a]
            for k in ("terms", "match", "over", "avoid"):
                g[k] += res[k]
            g["lint"] += serious
            g["chars"] += st["thai_chars"]
            g["cost"] += float(o[a].get("cost_usd") or 0)
            g["tokens"].append(total_tokens(o[a].get("usage") or {}))
            g["skill"] += int(any("thai-writing" in s for s in o[a].get("skills", [])))
            g["bash"] += int(any("thai_native.py" in b and " terms" in b for b in o[a].get("bash", [])))
            g["n"] += 1
            cells.append("%d/%d" % (res["match"], res["terms"]) + (" · แปลเกิน %d" % res["over"] if res["over"] else ""))
        per_task.append(cells)
    n = len(per_task)
    names = ARM_NAMES
    head = "| ตัวชี้วัด | " + " | ".join(names[a] for a in arms) + " |"
    sep = "|---|" + "---|" * len(arms)

    def pct(g):
        return 100.0 * g["match"] / g["terms"] if g["terms"] else 0.0

    lines = ["# ผล bench ศัพท์เทคนิค: วัดผลของคลังคำ", "",
             "- โจทย์ %d ข้อจาก `%s` (dev อ่าน = นโยบาย team, ผู้บริหาร/ลูกค้า/คนนอกสายเทค = นโยบาย formal)"
             % (n, _TASKS_PATH[0].relative_to(ROOT))]
    if "plugin-noglossary" in arms:
        lines.append("- `plugin ไม่มีคลังคำ` = plugin เดียวกันแต่ชี้ไปที่คลังคำว่าง ใช้แยกผลของคลังคำออกจากส่วนอื่นของ plugin")
    if "base-hint" in arms:
        lines.append("- `ไม่มี plugin + คำสั่งหนึ่งบรรทัด` = Claude ปกติที่เพิ่ม system prompt หนึ่งประโยคว่าให้เขียนไทยธรรมชาติแบบทีมเทคไทย ใช้แยกผลของ plugin ออกจากผลของการบอกให้ใส่ใจภาษาไทย")
    lines += [
             "- \"ตรงคลังคำ\" นับเฉพาะศัพท์ในโจทย์ที่คำตอบพูดถึงจริง และนับแบบเข้มงวด: ต้องเขียนตามที่คลังคำกำหนด ใช้คำพ้องความหมายก็นับเป็นไม่ตรง", "",
             "## สรุป", "", head, sep,
             "| ศัพท์ในโจทย์ที่เขียนตรงคลังคำ | " + " | ".join("%.0f%% (%d/%d)" % (pct(agg[a]), agg[a]["match"], agg[a]["terms"]) for a in arms) + " |",
             "| แปลศัพท์ที่ทีมพูดเป็นอังกฤษ (แปลเกิน) | " + " | ".join(str(agg[a]["over"]) for a in arms) + " |",
             "| ใช้คำที่คลังคำระบุว่าผิด | " + " | ".join(str(agg[a]["avoid"]) for a in arms) + " |",
             "| lint error+warn ต่อ 1,000 ตัวอักษรไทย | " + " | ".join("%.1f" % (1000.0 * agg[a]["lint"] / agg[a]["chars"] if agg[a]["chars"] else 0) for a in arms) + " |",
             "| skill ทำงานเอง | " + " | ".join(("%d/%d" % (agg[a]["skill"], n)) if a.startswith("plugin") else "–" for a in arms) + " |",
             "| Claude สั่งค้นศัพท์เอง (`terms`) | " + " | ".join(("%d/%d" % (agg[a]["bash"], n)) if a.startswith("plugin") else "–" for a in arms) + " |",
             "| ค่าใช้จ่ายเฉลี่ยต่อโจทย์ (USD) | " + " | ".join("%.3f" % (agg[a]["cost"] / n if n else 0) for a in arms) + " |", ""]
    pairs = [("plugin", "base")] + [tuple(p.stem[len("judgments-"):].split("-vs-"))
                                    for p in sorted(out.glob("judgments-*-vs-*.json")) if "@" not in p.stem]
    for pair in pairs:
        if pair[0] not in names or pair[1] not in names:
            continue
        path = judgments_path(out, pair)
        if not path.exists():
            continue
        j = json.loads(path.read_text(encoding="utf-8"))
        lines += ["### judge: %s เทียบ %s (blind สองรอบสลับตำแหน่ง)" % (names[pair[0]], names[pair[1]]), ""]
        lines += stats_lines(pair_stats(j, pair[0], pair[1], outputs), pair[0], pair[1], names) + ["",
                  "| เกณฑ์ | %s ชนะ | %s ชนะ | เสมอ |" % (names[pair[0]], names[pair[1]]), "|---|---|---|---|"]
        for k, label in (("overall", "รวม"), ("natural", "เป็นธรรมชาติ"), ("terms", "ศัพท์เทคนิค"),
                         ("register", "ระดับภาษา"), ("task", "ทำตามโจทย์")):
            c = {pair[0]: 0, pair[1]: 0, "tie": 0, "error": 0}
            for v in j.values():
                c[v["final"].get(k, "tie")] = c.get(v["final"].get(k, "tie"), 0) + 1
            lines.append("| %s | %d | %d | %d |" % (label, c[pair[0]], c[pair[1]], c["tie"]))
        lines.append("")
    lines += ["## รายโจทย์ (ตรงคลังคำ/ศัพท์ในโจทย์)", "",
              "| โจทย์ | นโยบาย | " + " | ".join(names[a] for a in arms) + " |", "|---|---|" + "---|" * len(arms)]
    lines += ["| %s |" % " | ".join(c) for c in per_task]
    lines += ["", "> judge เป็น Claude เหมือนกัน ใช้เป็นสัญญาณเบื้องต้น ตัวชี้วัดคลังคำคำนวณด้วย script ตายตัว", ""]
    (out / "report-terms.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    return 0


def cmd_sheet(args):
    """Blind sheet for human raters (ESA-lite, docs/research/10 §7d): answers shuffled per task,
    raters mark spans a Thai teammate would not write (small/large) and pick one; key saved apart."""
    out = Path(args.out)
    outputs = json.loads((out / "outputs.json").read_text(encoding="utf-8"))
    arms = tuple(a for a in args.pair.split(",") if a)
    if len(arms) != 2:
        raise SystemExit("--pair needs two arms, e.g. plugin,base-hint")
    rnd = random.Random(args.seed)
    key = {"pair": list(arms), "tasks": {}}
    lines = ["# ให้คะแนนแบบ blind", "",
             "แต่ละข้อมีคำขอหนึ่งข้อและคำตอบสองแบบ ไม่ต้องรู้ว่าแบบไหนมาจากไหน",
             "",
             "1. อ่านคำตอบทีละแบบ คัดลอกช่วงที่ **คนไทยที่เขียนงานแบบนี้เป็นประจำจะไม่เขียนแบบนี้** ลงในช่อง \"จุดที่สะดุด\" "
             "แล้ววงเล็บว่า เล็ก (อ่านแล้วสะดุดนิดหน่อย) หรือ ใหญ่ (ต้องแก้ก่อนส่ง ผิดความหมาย ผิดระดับภาษา)",
             "2. เลือกคำตอบที่คุณจะเขียนเองหรือส่งต่อได้เลยมากกว่า: ใส่ 1, 2 หรือ = (พอ ๆ กัน) ไม่ต้องสนใจความยาวหรือ format",
             "3. ส่งไฟล์กลับเป็น issue หรือ PR ใน `human/<ชื่อเล่น>.md` ใช้เวลาราว 4 นาทีต่อข้อ", ""]
    for t in load_tasks():
        o = outputs.get(t["id"])
        if not o or not all(o.get(a, {}).get("text") for a in arms):
            continue
        order = list(arms)
        rnd.shuffle(order)
        key["tasks"][t["id"]] = order
        lines += ["---", "", "## %s" % t["id"], "", "**คำขอ:** " + t["prompt"], ""]
        for i, arm in enumerate(order, 1):
            body = "\n".join("> " + ln if ln.strip() else ">" for ln in o[arm]["text"].splitlines())
            lines += ["**คำตอบ %d**" % i, "", body, "", "จุดที่สะดุดในคำตอบ %d: ____" % i, ""]
        lines += ["เลือก: ____  ·  เหตุผลสั้น ๆ: ____", ""]
    (out / "blind-sheet.md").write_text("\n".join(lines), encoding="utf-8")
    (out / "blind-key.json").write_text(json.dumps(key, indent=1), encoding="utf-8")
    print("wrote", out / "blind-sheet.md", "and blind-key.json (keep the key away from raters)")
    return 0


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--tasks", default=str(TASKS))
    sub = p.add_subparsers(dest="cmd", required=True)
    shared = argparse.ArgumentParser(add_help=False)
    shared.add_argument("--tasks", default=argparse.SUPPRESS, help="tasks JSON (default bench/tasks.json)")
    r = sub.add_parser("run", parents=[shared])
    r.add_argument("--arms", default="base,plugin", help="comma list: " + ",".join(KNOWN_ARMS))
    r.add_argument("--out", required=True)
    r.add_argument("--model", default="")
    r.add_argument("--jobs", type=int, default=4)
    r.add_argument("--max-turns", type=int, default=10)
    r.add_argument("--only", default="")
    r.set_defaults(func=cmd_run)
    j = sub.add_parser("judge", parents=[shared])
    j.add_argument("--pair", default="plugin,base", help="two arms to compare, e.g. plugin,plugin-noglossary")
    j.add_argument("--out", required=True)
    j.add_argument("--judge-model", default=DEFAULT_JUDGE,
                   help="judge model (default %s); another model writes judgments-A-vs-B@MODEL.json" % DEFAULT_JUDGE)
    j.add_argument("--jobs", type=int, default=4)
    j.add_argument("--only", default="")
    j.set_defaults(func=cmd_judge)
    tr = sub.add_parser("terms-report", parents=[shared])
    tr.add_argument("--out", required=True)
    tr.set_defaults(func=cmd_terms_report)
    rp = sub.add_parser("report", parents=[shared])
    rp.add_argument("--out", required=True)
    rp.set_defaults(func=cmd_report)
    sh = sub.add_parser("sheet", parents=[shared])
    sh.add_argument("--out", required=True)
    sh.add_argument("--seed", type=int, default=2569)
    sh.add_argument("--pair", default="plugin,base", help="two arms to compare, e.g. plugin-nocards,base-hint")
    sh.set_defaults(func=cmd_sheet)
    args = p.parse_args()
    _TASKS_PATH[0] = Path(args.tasks).resolve()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
