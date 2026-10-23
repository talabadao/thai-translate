#!/usr/bin/env python3
"""Offline eval of the prompt-hook router and translation triggers (docs/research/08 §9.1).

Reads bench/router-gold.json (bench prompts by id + new held-out prompts) and reports, per set:
  genre      router genre == gold genre (accuracy)
  core       pushed core cards vs gold `inject` (micro precision / recall)
  register   pushed register card vs gold `register`
  patterns   triggered pattern cards vs gold `patterns` (prompts with an English source ≥ 200 chars)
  english    hook output on English-only prompts (must be 0 chars)
  latency    `thai_native.py hook prompt` as a fresh process, p50 / p95 (ms)
  size       hook output: max chars, max estimated tokens
No LLM calls; config comes from a throwaway THAI_NATIVE_HOME so personal settings do not leak in.

Run: python3 tools/eval_router.py [--set new|bench|all] [--runs 3] [--verbose] [--json]
"""
import argparse
import json
import os
import re
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills" / "thai-writing" / "scripts" / "thai_native.py"
GOLD = ROOT / "bench" / "router-gold.json"


def load_items():
    data = json.loads(GOLD.read_text(encoding="utf-8"))
    tasks = {}
    for name in ("tasks.json", "tasks-terms.json"):
        for t in json.loads((ROOT / "bench" / name).read_text(encoding="utf-8"))["tasks"]:
            tasks[(name, t["id"])] = t["prompt"]
    items = []
    for it in data["items"]:
        it = dict(it)
        if "prompt" not in it:
            it["prompt"] = tasks[(it["task"], it["id"])]
        items.append(it)
    return items


def pr(tp, fp, fn):
    p = tp / float(tp + fp) if tp + fp else 1.0
    r = tp / float(tp + fn) if tp + fn else 1.0
    return p, r


def evaluate(items, tn, ti, runs, verbose):
    cfg = dict(tn.DEFAULTS, prompt_cards="on")  # evaluate the router even though push is off by default
    out = {}
    for name in ("bench", "new"):
        sub = [it for it in items if it["set"] == name]
        if not sub:
            continue
        acc = 0
        counts = {k: [0, 0, 0] for k in ("core", "register", "patterns", "pushed")}
        english_chars, sizes, tokens, lat, misses = [], [], [], [], []
        for it in sub:
            plan = ti.plan_cards(it["prompt"])
            note = tn.prompt_term_note(it["prompt"], cfg)
            cards = ti.prompt_cards_note(it["prompt"], cfg, None, 4000 - len(note) - 1)
            full = "\n".join(x for x in (note, cards) if x)
            gate = bool(re.search("[\u0e00-\u0e7f]|\\bthai\\b", it["prompt"], re.I))  # prompt_hook=auto
            genre = plan["genre"] if gate else None
            core = {plan["core"]} if (gate and plan["core"]) else set()
            reg = {plan["register"]} if (gate and plan["register"]) else set()
            acc += genre == it["genre"]
            if genre != it["genre"]:
                misses.append("%s genre %s ≠ %s" % (it["id"], genre, it["genre"]))
            for key, pred, gold in (("core", core, set(it["inject"])),
                                    ("register", reg, {it["register"]} if it.get("register") else set())):
                c = counts[key]
                c[0] += len(pred & gold)
                c[1] += len(pred - gold)
                c[2] += len(gold - pred)
                if pred != gold:
                    misses.append("%s %s %s ≠ %s" % (it["id"], key, sorted(pred), sorted(gold)))
            if it.get("patterns") is not None:
                src = ti.english_source(it["prompt"])
                pred = {c["id"] for c in ti.triggered_patterns(src)} if len(src) >= ti.SOURCE_MIN_CHARS else set()
                gold = set(it["patterns"])
                c = counts["patterns"]
                c[0] += len(pred & gold)
                c[1] += len(pred - gold)
                c[2] += len(gold - pred)
                if pred != gold:
                    misses.append("%s patterns +%s -%s" % (it["id"], sorted(pred - gold), sorted(gold - pred)))
            # what the hook actually pushed (dedupe off, budget on): every card id in the output
            pushed = {cid for cid in [plan["core"], plan["register"]] + plan["patterns"] if cid and cid in cards}
            gold_all = set(it["inject"]) | ({it["register"]} if it.get("register") else set()) | set(it.get("patterns") or [])
            c = counts["pushed"]
            c[0] += len(pushed & gold_all)
            c[1] += len(pushed - gold_all)
            c[2] += len(gold_all - pushed)
            if it.get("english_only"):
                english_chars.append(len(full))
            sizes.append(len(full))
            tokens.append(ti.estimate_tokens(cards))
            for _ in range(runs):
                t0 = time.perf_counter()
                subprocess.run([sys.executable, str(SCRIPT), "hook", "prompt"],
                               input=json.dumps({"prompt": it["prompt"], "session_id": "eval-%s-%f" % (it["id"], t0)}),
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE, encoding="utf-8", env=os.environ)
                lat.append((time.perf_counter() - t0) * 1000)
        lat.sort()
        res = {"n": len(sub), "genre_acc": acc / float(len(sub)),
               "english_only_prompts": len(english_chars), "english_only_max_chars": max(english_chars) if english_chars else 0,
               "latency_ms_p50": statistics.median(lat), "latency_ms_p95": lat[int(0.95 * (len(lat) - 1))],
               "max_chars": max(sizes), "max_card_tokens": max(tokens)}
        for key, (tp, fp, fn) in counts.items():
            p, r = pr(tp, fp, fn)
            res[key] = {"precision": round(p, 3), "recall": round(r, 3), "tp": tp, "fp": fp, "fn": fn}
        if verbose:
            res["misses"] = misses
        out[name] = res
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--set", choices=["all", "bench", "new"], default="all")
    ap.add_argument("--runs", type=int, default=3, help="hook process runs per prompt for latency")
    ap.add_argument("--verbose", action="store_true")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    home = tempfile.mkdtemp(prefix="thai-native-eval-")
    os.environ["THAI_NATIVE_HOME"] = home
    for k in list(os.environ):
        if (k.startswith("THAI_NATIVE_") and k != "THAI_NATIVE_HOME") or k.startswith("CLAUDE_PLUGIN_"):
            del os.environ[k]
    os.environ["THAI_NATIVE_PROMPT_CARDS"] = "on"  # off by default since the 0.2.0 A/B; evaluate the router itself
    sys.path.insert(0, str(SCRIPT.parent))
    import thai_native as tn
    import thai_index as ti
    items = [it for it in load_items() if args.set == "all" or it["set"] == args.set]
    res = evaluate(items, tn, ti, args.runs, args.verbose)
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=1))
        return 0
    for name, r in res.items():
        print("== %s (%d prompts)" % (name, r["n"]))
        print("  genre accuracy        %.2f" % r["genre_acc"])
        for key in ("core", "register", "patterns", "pushed"):
            m = r[key]
            print("  %-21s P %.2f  R %.2f  (tp %d fp %d fn %d)" % (key + (" (all cards)" if key == "pushed" else ""),
                                                                 m["precision"], m["recall"], m["tp"], m["fp"], m["fn"]))
        print("  english-only output   %d prompts, max %d chars" % (r["english_only_prompts"], r["english_only_max_chars"]))
        print("  hook latency          p50 %.0f ms  p95 %.0f ms (fresh process)" % (r["latency_ms_p50"], r["latency_ms_p95"]))
        print("  hook output           max %d chars · cards max ≈%d tokens" % (r["max_chars"], r["max_card_tokens"]))
        for m in r.get("misses", []):
            print("    miss: " + m)
    return 0


if __name__ == "__main__":
    sys.exit(main())
