#!/usr/bin/env python3
"""Multi-turn session bench: cost and time when thai-native is used through a whole work session.

Each scenario in bench/sessions.json is one session: turn 1 starts it with --session-id, every
later turn continues it with --resume, so the skill loads once and the hooks run on every turn
(English turns included). Same arms as tools/bench.py (base, base-hint, plugin, ...).

  python3 tools/bench_session.py run    --out bench/results/session-2026-10-23 --arms base,base-hint,plugin --reps 1
  python3 tools/bench_session.py report --out bench/results/session-2026-10-23

Needs a logged-in Claude Code. No judge here: quality is measured by tools/bench.py; this
measures what continuous use costs (USD, wall-clock seconds, tokens) and lint per Thai turn.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import statistics
import subprocess
import sys
import tempfile
import time
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import bench  # noqa: E402

SESSIONS = ROOT / "bench" / "sessions.json"


def turn_cmd(prompt, arm, model, max_turns, session_id, first):
    cmd = ["claude", "-p", prompt, "--output-format", "stream-json", "--verbose",
           "--max-turns", str(max_turns), "--tools", bench.BENCH_TOOLS,
           "--allowedTools", "Skill", "Read", "Bash(python3:*)"] + bench.ISOLATE
    cmd += ["--session-id", session_id] if first else ["--resume", session_id]
    if model:
        cmd += ["--model", model]
    if arm.startswith("plugin"):
        cmd += ["--plugin-dir", str(ROOT)]
    if arm == "base-hint":
        cmd += ["--append-system-prompt", bench.BASE_HINT]
    return cmd


def hook_events(lines):
    """Counts of hook outputs in one turn's stream: prompt-hook notes and Stop-gate blocks."""
    notes = blocks = 0
    for line in lines:
        if '"hook_response"' not in line:
            continue
        try:
            ev = json.loads(line)
        except ValueError:
            continue
        out = ev.get("stdout") or ev.get("output") or ""
        name = json.dumps(ev)
        if "UserPromptSubmit" in name and "additionalContext" in out:
            notes += 1
        if '"decision": "block"' in out:
            blocks += 1
    return notes, blocks


def run_session(scenario, arm, rep, out_dir, model, max_turns):
    raw = out_dir / "raw" / ("%s-%s-r%d.jsonl" % (scenario["id"], arm, rep))
    raw.parent.mkdir(parents=True, exist_ok=True)
    sid = str(uuid.uuid4())
    turns = []
    prev_cum = 0.0
    with tempfile.TemporaryDirectory(prefix="tn-session-") as work:
        env = bench.arm_env(arm, out_dir)
        with raw.open("w", encoding="utf-8") as fh:
            for i, turn in enumerate(scenario["turns"]):
                t0 = time.perf_counter()
                proc = subprocess.run(turn_cmd(turn["prompt"], arm, model, max_turns, sid, i == 0), cwd=work,
                                      capture_output=True, text=True, timeout=900, env=env, stdin=subprocess.DEVNULL)
                wall = time.perf_counter() - t0
                fh.write(proc.stdout)
                lines = proc.stdout.splitlines()
                info = bench.parse_stream(lines)
                notes, blocks = hook_events(lines)
                # total_cost_usd of a resumed -p run is the session's running total, not this turn's
                cum = float(info["cost_usd"] or 0.0)
                cost = max(0.0, cum - prev_cum)
                prev_cum = max(prev_cum, cum)
                turns.append({"i": i, "lang": turn["lang"], "genre": turn.get("genre", ""), "text": info["text"],
                              "cost_usd": cost, "cost_cum": cum, "wall_s": round(wall, 2),
                              "duration_ms": _duration(lines), "usage": info["usage"], "skills": info["skills"],
                              "reads": info["reads"], "bash": info["bash"], "api_turns": info["turns"],
                              "hook_notes": notes, "stop_blocks": blocks, "returncode": proc.returncode,
                              "error": proc.stderr[-300:] if proc.returncode and not info["text"] else ""})
    return {"scenario": scenario["id"], "arm": arm, "rep": rep, "session_id": sid, "turns": turns}


def _duration(lines):
    for line in reversed(lines):
        if '"type":"result"' in line.replace(" ", ""):
            try:
                return json.loads(line).get("duration_ms")
            except ValueError:
                return None
    return None


def cmd_run(args):
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    data = json.loads(SESSIONS.read_text(encoding="utf-8"))
    path = out / "sessions.json"
    done = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else []
    have = {(d["scenario"], d["arm"], d["rep"]) for d in done if all(t["text"] for t in d["turns"])}
    arms = [a for a in args.arms.split(",") if a]
    jobs = [(s, a, r) for r in range(1, args.reps + 1) for s in data["scenarios"] for a in arms
            if (s["id"], a, r) not in have]
    print("running %d sessions" % len(jobs))
    with cf.ThreadPoolExecutor(max_workers=args.jobs) as pool:
        futs = [pool.submit(run_session, s, a, r, out, args.model, args.max_turns) for s, a, r in jobs]
        for fut in cf.as_completed(futs):
            res = fut.result()
            done = [d for d in done if (d["scenario"], d["arm"], d["rep"]) != (res["scenario"], res["arm"], res["rep"])]
            done.append(res)
            path.write_text(json.dumps(done, ensure_ascii=False, indent=1), encoding="utf-8")
            print("  %-20s %-10s r%d  $%.3f  %.0fs  failed turns %d" % (
                res["scenario"], res["arm"], res["rep"], sum(t["cost_usd"] for t in res["turns"]),
                sum(t["wall_s"] for t in res["turns"]), sum(1 for t in res["turns"] if not t["text"])))
    return 0


def _per_turn_costs(done):
    """Older records stored the running total in cost_usd: turn them into per-turn costs."""
    for d in done:
        if d["turns"] and "cost_cum" not in d["turns"][0]:
            prev = 0.0
            for t in d["turns"]:
                cum = float(t["cost_usd"] or 0.0)
                t["cost_cum"], t["cost_usd"] = cum, max(0.0, cum - prev)
                prev = max(prev, cum)
    return done


def cmd_report(args):
    out = Path(args.out)
    done = _per_turn_costs(json.loads((out / "sessions.json").read_text(encoding="utf-8")))
    arms = [a for a in bench.KNOWN_ARMS if any(d["arm"] == a for d in done)]
    names = bench.ARM_NAMES
    agg = {}
    for d in done:
        g = agg.setdefault(d["arm"], {"sessions": 0, "cost": 0.0, "wall": 0.0, "api_s": 0.0, "tokens": 0, "out": 0,
                                      "th": [], "en": [], "lint": 0, "chars": 0, "notes": 0, "blocks": 0,
                                      "turns": 0, "skill_turns": 0, "wall_th": [], "wall_en": []})
        g["sessions"] += 1
        for t in d["turns"]:
            g["turns"] += 1
            g["cost"] += t["cost_usd"]
            g["wall"] += t["wall_s"]
            g["api_s"] += (t["duration_ms"] or 0) / 1000.0
            g["tokens"] += bench.total_tokens(t["usage"])
            g["out"] += int((t["usage"] or {}).get("output_tokens") or 0)
            g["notes"] += t["hook_notes"]
            g["blocks"] += t["stop_blocks"]
            g["skill_turns"] += 1 if t["skills"] else 0
            (g["th"] if t["lang"] == "th" else g["en"]).append(t["cost_usd"])
            (g["wall_th"] if t["lang"] == "th" else g["wall_en"]).append(t["wall_s"])
            if t["lang"] == "th" and t["text"]:
                stats, serious = bench.lint_stats(t["text"], bench.GENRE_MAP.get(t["genre"], t["genre"]))
                g["lint"] += serious
                g["chars"] += stats["thai_chars"]
    n_sc = len({d["scenario"] for d in done})
    reps = max(d["rep"] for d in done)

    def per_session(a, key):
        return agg[a][key] / agg[a]["sessions"] if agg[a]["sessions"] else 0

    head = "| | " + " | ".join(names.get(a, a) for a in arms) + " |"
    sep = "|---|" + "---|" * len(arms)
    base = agg.get("base")

    def rel(a, key):
        if not base or a == "base" or not base[key]:
            return ""
        return " (%+.0f%%)" % (100.0 * (per_session(a, key) / per_session("base", key) - 1))

    lines = ["# bench ต่อเนื่องหลายรอบในบทสนทนาเดียว", "",
             "- %d สถานการณ์ จาก `bench/sessions.json` · รันซ้ำ %d รอบ · model `claude-sonnet-5-5` · แต่ละรอบส่งต่อด้วย `--resume` ใน session เดียวกัน" % (n_sc, reps),
             "- มีรอบภาษาอังกฤษปนอยู่ด้วย เพื่อดูว่า plugin เพิ่มต้นทุนกับงานที่ไม่ใช่ภาษาไทยแค่ไหน", "",
             head, sep,
             "| ค่าใช้จ่ายต่อ session (USD) | " + " | ".join("%.3f%s" % (per_session(a, "cost"), rel(a, "cost")) for a in arms) + " |",
             "| เวลารอจริงต่อ session (วินาที) | " + " | ".join("%.0f%s" % (per_session(a, "wall"), rel(a, "wall")) for a in arms) + " |",
             "| เวลาฝั่ง API ต่อ session (วินาที) | " + " | ".join("%.0f%s" % (per_session(a, "api_s"), rel(a, "api_s")) for a in arms) + " |",
             "| token รวมต่อ session (รวม cache) | " + " | ".join("%s%s" % (format(int(per_session(a, "tokens")), ","), rel(a, "tokens")) for a in arms) + " |",
             "| output token ต่อ session | " + " | ".join("%s" % format(int(per_session(a, "out")), ",") for a in arms) + " |",
             "| ค่าใช้จ่ายเฉลี่ยต่อรอบภาษาไทย (USD) | " + " | ".join("%.3f" % (statistics.mean(agg[a]["th"]) if agg[a]["th"] else 0) for a in arms) + " |",
             "| ค่าใช้จ่ายเฉลี่ยต่อรอบภาษาอังกฤษ (USD) | " + " | ".join("%.3f" % (statistics.mean(agg[a]["en"]) if agg[a]["en"] else 0) for a in arms) + " |",
             "| เวลารอมัธยฐานต่อรอบภาษาไทย (วินาที) | " + " | ".join("%.1f" % (statistics.median(agg[a]["wall_th"]) if agg[a]["wall_th"] else 0) for a in arms) + " |",
             "| เวลารอมัธยฐานต่อรอบภาษาอังกฤษ (วินาที) | " + " | ".join("%.1f" % (statistics.median(agg[a]["wall_en"]) if agg[a]["wall_en"] else 0) for a in arms) + " |",
             "| lint error+warn ต่อ 1,000 ตัวอักษรไทย | " + " | ".join("%.2f" % (1000.0 * agg[a]["lint"] / agg[a]["chars"] if agg[a]["chars"] else 0) for a in arms) + " |",
             "| รอบที่เรียก skill / รอบทั้งหมด | " + " | ".join(("%d/%d" % (agg[a]["skill_turns"], agg[a]["turns"])) if a.startswith("plugin") else "–" for a in arms) + " |",
             "| รอบที่ hook บอกศัพท์ / ด่านคำตอบสั่งแก้ | " + " | ".join(("%d / %d" % (agg[a]["notes"], agg[a]["blocks"])) if a.startswith("plugin") else "–" for a in arms) + " |",
             "", "## รายรอบ (ค่าใช้จ่าย USD · เวลารอ วินาที)", ""]
    for sc in sorted({d["scenario"] for d in done}):
        lines += ["### %s" % sc, "", "| รอบ | ภาษา | " + " | ".join(names.get(a, a) for a in arms) + " |",
                  "|---|---|" + "---|" * len(arms)]
        rows = {}
        for d in done:
            if d["scenario"] != sc:
                continue
            for t in d["turns"]:
                rows.setdefault(t["i"], {"lang": t["lang"]}).setdefault(d["arm"], []).append(t)
        for i in sorted(rows):
            cells = []
            for a in arms:
                ts = rows[i].get(a) or []
                cells.append("%.3f · %.0f" % (statistics.mean(x["cost_usd"] for x in ts), statistics.mean(x["wall_s"] for x in ts)) if ts else "–")
            lines.append("| %d | %s | %s |" % (i + 1, rows[i]["lang"], " | ".join(cells)))
        lines.append("")
    (out / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[:20]))
    return 0


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--out", required=True)
    r.add_argument("--arms", default="base,base-hint,plugin")
    r.add_argument("--reps", type=int, default=1)
    r.add_argument("--model", default="claude-sonnet-5-5")
    r.add_argument("--max-turns", type=int, default=10)
    r.add_argument("--jobs", type=int, default=3)
    r.set_defaults(func=cmd_run)
    rp = sub.add_parser("report")
    rp.add_argument("--out", required=True)
    rp.set_defaults(func=cmd_report)
    args = p.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
