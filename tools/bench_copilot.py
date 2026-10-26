#!/usr/bin/env python3
"""Judge the bench answers with non-Claude models in GitHub Copilot Chat (VS Code), blind.

Every judge so far is Claude, and the plugin was tuned against Claude judges. This tool lets
OpenAI, Google or other models in Copilot judge the same answer pairs with the same prompt.

  python3 tools/bench_copilot.py export --out ~/thai-native-judge
      # writes blind packets + a /thai-judge prompt file to a folder OUTSIDE the repo
      # (the judge must not be able to open outputs.json or the key)
  python3 tools/bench_copilot.py plan --from ~/thai-native-judge \
      --models gpt-5.3-codex,luna
      # writes one checklist of /thai-judge commands for every model × packet
  # open ~/thai-native-judge in VS Code, pick a model, and for each packet start a NEW chat:
  #     /thai-judge packet=g1 model=gpt-6
  python3 tools/bench_copilot.py cli --from ~/thai-native-judge --models gpt-6-astra,gemini-4-argon
      # or, from the terminal: Copilot CLI, one fresh session per model x packet (no chat needed)
  python3 tools/bench_copilot.py import --from ~/thai-native-judge
      # verdicts/<model>/<packet>.jsonl -> judgments-…@copilot-<model>.json in each result folder
  python3 tools/bench_copilot.py report
      # bench/results/copilot-judge/README.md: every judge (Claude and Copilot) side by side

Each task is judged twice with A/B swapped; the two orders sit in different packets, so the
judge never sees the same pair twice in one chat. A task counts as a win only when both orders
agree (as in bench.py judge).
"""
from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import random
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

PAIR = ("plugin-krap", "base-hint")
# (group, result folder, task file): group g = outside tech, t = tech team work
SETS = [
    ("g", "bench/results/general-2026-10-24", "bench/tasks-general.json"),
    ("t", "bench/results/2026-10-24-v4", "bench/tasks.json"),
    ("t", "bench/results/terms-2026-10-24-v4", "bench/tasks-terms.json"),
]
GROUP_NAMES = {"g": "งานนอกสายเทค", "t": "งานทีมเทค"}
KEY_PATH = ROOT / "bench" / "results" / "copilot-judge" / "key.json"
REPORT_PATH = ROOT / "bench" / "results" / "copilot-judge" / "README.md"
FIELDS = ("natural", "register", "terms", "task", "overall")
CLAUDE_JUDGES = ("opus", "fable", "haiku", "sonnet")


def judge_prompt_parts():
    """Persona and criteria lines of bench.py's JUDGE_PROMPT, so both judges read the same rules."""
    from bench import JUDGE_PROMPT
    persona = JUDGE_PROMPT.split("\n", 1)[0].strip()
    start = JUDGE_PROMPT.index("ตัดสินเฉพาะสิ่งที่")
    end = JUDGE_PROMPT.index("ตอบเป็น JSON")
    return persona, JUDGE_PROMPT[start:end].strip()


def slug(name: str) -> str:
    s = re.sub(r"[^a-z0-9.]+", "-", name.strip().lower()).strip("-")
    return s or "model"


def _seed(*parts) -> int:
    return int(hashlib.sha1("|".join(map(str, parts)).encode("utf-8")).hexdigest()[:8], 16)


def collect_items():
    """[(group, folder, task, outputs, plugin_is_A_in_order1)] for every task both arms answered."""
    root = ROOT
    items = []
    for group, folder, task_file in SETS:
        outputs = json.loads((root / folder / "outputs.json").read_text(encoding="utf-8"))
        tasks = json.loads((root / task_file).read_text(encoding="utf-8"))["tasks"]
        for t in tasks:
            o = outputs.get(t["id"]) or {}
            if all((o.get(a) or {}).get("text") for a in PAIR):
                first_a = random.Random(_seed("order", folder, t["id"])).random() < 0.5
                items.append((group, folder, t, o, first_a))
    return items


def cmd_export(args) -> int:
    out = Path(args.out).expanduser().resolve()
    repo_root = ROOT.resolve()
    if repo_root in out.parents or out == repo_root:
        print("--out must be outside the repo: an agent in VS Code could otherwise open outputs.json "
              "or the key and stop being blind", file=sys.stderr)
        return 2
    persona, criteria = judge_prompt_parts()
    (out / "packets").mkdir(parents=True, exist_ok=True)
    (out / "verdicts").mkdir(exist_ok=True)
    (out / ".github" / "prompts").mkdir(parents=True, exist_ok=True)
    key = {"pair": list(PAIR), "items": {}, "packets": {}}
    items = collect_items()
    for group in ("g", "t"):
        mine = [x for x in items if x[0] == group]
        n_packet = 0
        for order in (1, 2):
            rows = list(mine)
            random.Random(_seed("shuffle", group, order)).shuffle(rows)
            for start in range(0, len(rows), args.batch):
                n_packet += 1
                packet = "%s%d" % (group, n_packet)
                lines = ["# ชุด %s" % packet, "",
                         "แต่ละข้อมีคำขอของผู้ใช้หนึ่งข้อและคำตอบสองแบบ (A และ B) ทุกข้อแยกจากกัน", ""]
                ids = []
                for i, (_g, folder, t, o, first_a) in enumerate(rows[start:start + args.batch], 1):
                    item = "%s-%02d" % (packet, i)
                    plugin_a = first_a if order == 1 else not first_a
                    a, b = (o[PAIR[0]]["text"], o[PAIR[1]]["text"]) if plugin_a else \
                        (o[PAIR[1]]["text"], o[PAIR[0]]["text"])
                    lines += ["---", "", "## ข้อ %s" % item, "", "<request>", t["prompt"].strip(), "</request>", "",
                              "<answer_A>", a.strip(), "</answer_A>", "", "<answer_B>", b.strip(), "</answer_B>", ""]
                    key["items"][item] = {"folder": folder, "task": t["id"], "order": order,
                                          "plugin_is": "A" if plugin_a else "B"}
                    ids.append(item)
                key["packets"][packet] = ids
                (out / "packets" / ("%s.md" % packet)).write_text("\n".join(lines), encoding="utf-8")
    orders = {1: [], 2: []}
    for packet, ids in key["packets"].items():
        orders[key["items"][ids[0]]["order"]].append(packet)
    order1 = " ".join(sorted(orders[1], key=_packet_sort_key))
    order2 = " ".join(sorted(orders[2], key=_packet_sort_key))
    prompt = PROMPT_TEMPLATE.format(persona=persona, criteria=criteria, order1=order1, order2=order2)
    (out / ".github" / "prompts" / "thai-judge.prompt.md").write_text(prompt, encoding="utf-8")
    packets = sorted(key["packets"], key=lambda p: (p[0], int(p[1:])))
    (out / "README.md").write_text(GUIDE_TEMPLATE.format(
        packets=" ".join(packets), n=len(packets), order1=order1, order2=order2,
        order1_csv=order1.replace(" ", ","), order2_csv=order2.replace(" ", ","),
        g=" ".join(p for p in packets if p[0] == "g"), t=" ".join(p for p in packets if p[0] == "t")),
        encoding="utf-8")
    KEY_PATH.parent.mkdir(parents=True, exist_ok=True)
    KEY_PATH.write_text(json.dumps(key, ensure_ascii=False, indent=1), encoding="utf-8")
    print("wrote %d packets (%d items) to %s" % (len(packets), len(key["items"]), out))
    print("key (keep out of the judge folder): %s" % KEY_PATH)
    return 0


def _packet_sort_key(name: str):
    return (name[0], int(name[1:]))


def cmd_plan(args) -> int:
    """Write a checklist for every requested Copilot model and blind packet."""
    src = Path(args.src).expanduser().resolve()
    packets_dir = src / "packets"
    packets = sorted((p.stem for p in packets_dir.glob("*.md")), key=_packet_sort_key)
    models = []
    for raw in args.models.split(","):
        model = raw.strip()
        if model and model not in models:
            models.append(model)
    if not packets:
        print("no packets/*.md files in %s" % src, file=sys.stderr)
        return 2
    if not models:
        print("--models must contain at least one model name", file=sys.stderr)
        return 2

    lines = [
        "# รัน thai-judge ครบทุก model",
        "",
        "รายการนี้สร้างจาก packet ที่มีอยู่ในโฟลเดอร์นี้ และไม่เลือก model ให้แทน Copilot",
        "เพราะ model picker อยู่ใน VS Code การตัดสินยังต้องเปิดแชตใหม่ต่อหนึ่ง packet",
        "",
        "## วิธีใช้",
        "",
        "1. เลือก model ตามหัวข้อ แล้วเปิดแชตใหม่ในแต่ละ packet",
        "2. รันคำสั่งในรายการให้ครบ โดยใช้ชื่อ model เดิมตลอดชุด",
        "3. เมื่อเสร็จแล้วกลับไปที่ repo แล้วรัน `import` และ `report` ด้านล่าง",
        "",
        "## คำสั่ง",
        "",
    ]
    done = 0
    total = len(models) * len(packets)
    for model in models:
        lines += ["### %s" % model, ""]
        model_dir = src / "verdicts" / model
        for packet in packets:
            exists = any(model_dir.glob(packet + ".*"))
            marker = "x" if exists else " "
            if exists:
                done += 1
            lines.append("- [%s] `/thai-judge packet=%s model=%s`" % (marker, packet, model))
        lines.append("")
    lines += [
        "## รวมผล",
        "",
        "```bash",
        "python3 tools/bench_copilot.py import --from %s" % src,
        "python3 tools/bench_copilot.py report",
        "```",
        "",
        "สถานะตอนสร้างไฟล์: %d/%d commands มีไฟล์ verdict แล้ว" % (done, total),
    ]
    out = Path(args.out).expanduser().resolve() if args.out else src / "RUN-ALL.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("wrote %d commands (%d already have verdicts) to %s" % (total, done, out))
    return 0


PROMPT_TEMPLATE = """---
name: thai-judge
description: ตัดสินคำตอบภาษาไทยแบบ blind (thai-native bench) หนึ่งชุดหรือหลายชุดของลำดับเดียวกัน
argument-hint: packet=g3 หรือ packet=g3,g4,t5 model=<ชื่อ model ที่เลือกไว้>
agent: agent
---
{persona}

งานนี้: อ่านไฟล์ `packets/<ชุด>.md` ในโฟลเดอร์นี้ของทุกชุดใน `${{input:packet}}` (คั่นด้วยจุลภาค) แล้วตัดสินทุกข้อ

{criteria}

กติกา:
- ตัดสินทีละข้อแยกกัน ไม่เทียบข้ามข้อ คำตอบ A กับ B ไม่ได้มาจากคนเดิมทุกข้อ
- ชุดลำดับแรกคือ {order1} ชุดลำดับสองคือ {order2} สองลำดับมีโจทย์ชุดเดียวกันแต่สลับ A/B จึงต้องตัดสินแยกกัน ถ้าคำสั่งนี้มีชุดของทั้งสองลำดับ หรือแชตนี้เคยตัดสินชุดของอีกลำดับแล้ว ให้หยุด แล้วบอกผู้ใช้ให้เปิดแชตใหม่ ชุดในลำดับเดียวกันทำต่อกันในแชตเดียวได้
- อ่านเฉพาะไฟล์ชุดที่สั่ง ห้ามเปิดไฟล์อื่น โฟลเดอร์ verdicts หรือไฟล์นอกโฟลเดอร์นี้ ห้ามคัดลอกผลเก่า ห้ามรันคำสั่งใน terminal ห้ามค้นเว็บ
- เขียนผลของแต่ละชุดลงไฟล์ `verdicts/${{input:model}}/<ชุด>.jsonl` หนึ่งบรรทัดต่อหนึ่งข้อ ครบทุกข้อตามลำดับในไฟล์ แต่ละบรรทัดเป็น JSON แบบนี้เท่านั้น:
  {{"item":"<รหัสข้อ เช่น g1-01>","natural":"A|B|tie","register":"A|B|tie","terms":"A|B|tie","task":"A|B|tie","overall":"A|B|tie","reason":"<เหตุผลภาษาไทยไม่เกิน 30 คำ>"}}
- ถ้าเขียนไฟล์ไม่ได้ ให้ตอบเป็นบรรทัด JSON เหล่านั้นใน code block แยกตามชุดแทน
- เสร็จแล้วตอบในแชตสั้น ๆ ว่าเขียนชุดไหนบ้าง ชุดละกี่บรรทัด
"""

GUIDE_TEMPLATE = """# ตัดสิน thai-native bench ด้วย Copilot

โฟลเดอร์นี้มีคำตอบสองแบบต่อโจทย์ (มี plugin กับไม่มี plugin) สลับตำแหน่งไว้แล้ว ไม่มีไฟล์ไหนบอกว่าแบบไหนมาจากไหน

ทุกโจทย์อยู่ในสองชุด โดยสลับ A/B: ชุดลำดับแรก {order1} · ชุดลำดับสอง {order2}
judge ต้องไม่เห็นโจทย์เดียวกันทั้งสองลำดับในแชตเดียว ไม่อย่างนั้นจะลอกคำตัดสินเดิม

1. เปิดโฟลเดอร์นี้ใน VS Code (File → Open Folder) เท่านั้น ไม่ใช่โฟลเดอร์แม่หรือโฟลเดอร์ repo
2. เปิด Copilot Chat เลือกโหมด Agent แล้วเลือก model ที่จะใช้เป็น judge
3. แชตที่ 1 (ลำดับแรก): `/thai-judge packet={order1_csv} model=<ชื่อ model>`
4. **New Chat** แล้วแชตที่ 2 (ลำดับสอง): `/thai-judge packet={order2_csv} model=<ชื่อ model>`
5. ถ้า model ทำไม่ครบทุกชุดในครั้งเดียว ให้สั่งชุดที่เหลือในแชตเดียวกันได้ ตราบใดที่เป็นลำดับเดียวกัน
6. ใช้ชื่อ model เดิมทุกชุดของ model เดียวกัน เช่น `gpt-6` หรือ `gemini-4-argon`

ทั้งหมด {n} ชุด
- งานนอกสายเทค: {g}
- งานทีมเทค: {t}

ถ้าจะเตรียมรายการคำสั่งให้หลาย model พร้อมกัน ให้รันจาก repo:

```bash
python3 tools/bench_copilot.py plan --from <path ของโฟลเดอร์นี้> --models <model-1>,<model-2>
```

ถ้า model ตอบเป็น code block แทนการเขียนไฟล์ ให้ก๊อปบรรทัด JSON ไปบันทึกเป็น `verdicts/<ชื่อ model>/<ชุด>.jsonl` เอง

เสร็จแล้วกลับไปที่โฟลเดอร์ repo แล้วรัน:

```bash
python3 tools/bench_copilot.py import --from <path ของโฟลเดอร์นี้>
python3 tools/bench_copilot.py report
```
"""

LINE_RX = re.compile(r"\{[^{}]*\"item\"[^{}]*\}")


def parse_verdicts(text: str) -> dict:
    """item -> verdict dict; tolerates code fences, blank lines and chatter around the JSON."""
    out = {}
    for m in LINE_RX.finditer(text):
        try:
            v = json.loads(m.group(0))
        except ValueError:
            continue
        if isinstance(v, dict) and v.get("item") and v.get("overall") in ("A", "B", "tie"):
            out[str(v["item"]).strip()] = v
    return out


CLI_PROMPT = """{persona}

ด้านล่างคือชุดคำถามหนึ่งชุด แต่ละข้อมีคำขอของผู้ใช้หนึ่งข้อและคำตอบสองแบบ (A และ B) ทุกข้อแยกจากกัน

{criteria}

กติกา:
- ตัดสินทีละข้อแยกกัน ไม่เทียบข้ามข้อ คำตอบ A กับ B ไม่ได้มาจากคนเดิมทุกข้อ
- ไม่ต้องใช้เครื่องมือ ไม่ต้องอ่านหรือเขียนไฟล์ ตอบในข้อความเท่านั้น
- ตอบเป็น JSON หนึ่งบรรทัดต่อหนึ่งข้อ ครบทุกข้อตามลำดับ ไม่มีข้อความอื่น:
  {{"item":"<รหัสข้อ เช่น g1-01>","natural":"A|B|tie","register":"A|B|tie","terms":"A|B|tie","task":"A|B|tie","overall":"A|B|tie","reason":"<เหตุผลภาษาไทยไม่เกิน 30 คำ>"}}

{packet}
"""


def _model_specs(text: str) -> list:
    """'gpt-6-astra=astra,gemini-4-argon' -> [(cli model id, verdict folder name)]."""
    out = []
    for raw in text.split(","):
        raw = raw.strip()
        if not raw:
            continue
        cli_id, _, folder = raw.partition("=")
        out.append((cli_id.strip(), (folder or cli_id).strip()))
    return out


def cmd_cli(args) -> int:
    """Judge packets with Copilot CLI: one fresh non-interactive session per model x packet, so the
    two orders of a task are always judged independently. Packets already judged are skipped."""
    import shutil
    import tempfile
    src = Path(args.src).expanduser().resolve()
    packets = sorted((p.stem for p in (src / "packets").glob("*.md")), key=_packet_sort_key)
    if args.packets:
        wanted = [x.strip() for x in args.packets.split(",") if x.strip()]
        packets = [p for p in packets if p in wanted]
    specs = _model_specs(args.models)
    if not packets or not specs:
        print("no packets or no --models", file=sys.stderr)
        return 2
    exe = args.copilot or shutil.which("copilot")
    if not exe and not args.dry_run:
        print("copilot not found: npm install -g @github/copilot (or brew install --cask copilot-cli), "
              "then run copilot once and /login", file=sys.stderr)
        return 2
    persona, criteria = judge_prompt_parts()
    failures = 0
    for cli_id, folder in specs:
        out_dir = src / "verdicts" / folder
        for packet in packets:
            target = out_dir / ("%s.jsonl" % packet)
            if target.exists() and not args.force:
                print("skip  %-18s %s (already judged)" % (folder, packet))
                continue
            text = (src / "packets" / ("%s.md" % packet)).read_text(encoding="utf-8")
            prompt = CLI_PROMPT.format(persona=persona, criteria=criteria, packet=text)
            cmd = [exe or "copilot", "-p", prompt, "-s", "--model", cli_id] + (args.extra or [])
            if args.dry_run:
                print("would run: copilot -p <prompt %d chars + %s> -s --model %s %s -> %s" % (
                    len(prompt) - len(text), packet, cli_id, " ".join(args.extra or []), target))
                continue
            expected = set((json.loads(KEY_PATH.read_text(encoding="utf-8"))["packets"].get(packet)) or [])
            # an empty working directory: no workspace files, no repo instructions, nothing to copy from
            print("run   %-18s %s (model %s, usually 1-2 min)..." % (folder, packet, cli_id), flush=True)
            with tempfile.TemporaryDirectory(prefix="tn-copilot-") as work:
                try:
                    proc = subprocess.run(cmd, cwd=work, capture_output=True, text=True, timeout=args.timeout,
                                          stdin=subprocess.DEVNULL)   # never wait for input that nobody sees
                    stdout, err = proc.stdout, proc.stderr
                except subprocess.TimeoutExpired:
                    stdout, err = "", "timeout after %ds" % args.timeout
            got = parse_verdicts(stdout)
            if not got:
                failures += 1
                print("FAIL  %-18s %s: no verdict lines · %s" % (folder, packet, (err or stdout).strip()[-300:]))
                continue
            out_dir.mkdir(parents=True, exist_ok=True)
            target.write_text("\n".join(json.dumps(got[i], ensure_ascii=False) for i in got) + "\n", encoding="utf-8")
            missing = sorted(expected - set(got)) if expected else []
            print("ok    %-18s %s: %d lines%s" % (folder, packet, len(got),
                                                  (" · missing %s" % ", ".join(missing)) if missing else ""))
            if missing:
                failures += 1
    return 1 if failures else 0


def cmd_import(args) -> int:
    src = Path(args.src).expanduser().resolve()
    key = json.loads(KEY_PATH.read_text(encoding="utf-8"))
    pair = tuple(key["pair"])
    vdir = src / "verdicts"
    models = sorted(p for p in vdir.iterdir() if p.is_dir()) if vdir.is_dir() else []
    if args.models:
        selected = set(args.models.split(","))
        models = [p for p in models if p.name in selected]
    if not models:
        print("no verdicts/<model>/ folders in %s" % src, file=sys.stderr)
        return 2
    status = 0
    for mdir in models:
        judge = "copilot-" + slug(mdir.name)
        got = {}
        for f in sorted(mdir.glob("*.jsonl")) + sorted(mdir.glob("*.json")) + sorted(mdir.glob("*.md")):
            got.update(parse_verdicts(f.read_text(encoding="utf-8")))
        unknown = sorted(set(got) - set(key["items"]))
        missing = sorted(set(key["items"]) - set(got))
        per_task = {}
        for item, info in key["items"].items():
            per_task.setdefault((info["folder"], info["task"]), {})[info["order"]] = (item, info)
        written = {}
        incomplete = 0
        copies = 0
        for (folder, task), orders in per_task.items():
            if not all(o in orders and orders[o][0] in got for o in (1, 2)):
                incomplete += 1
                continue
            verdicts = []
            for o in (1, 2):
                item, info = orders[o]
                v = got[item]
                plugin_a = info["plugin_is"] == "A"
                mapped = {}
                for k in FIELDS:
                    val = v.get(k, "tie")
                    mapped[k] = (pair[0] if (val == "A") == plugin_a else pair[1]) if val in ("A", "B") else "tie"
                mapped["reason"] = str(v.get("reason", ""))[:300]
                mapped["%s_was" % pair[0]] = info["plugin_is"]
                mapped["_item"] = item
                verdicts.append(mapped)
            final = {}
            for k in FIELDS:
                x, y = verdicts[0][k], verdicts[1][k]
                final[k] = x if x == y and x in pair else "tie"
            copies += mirrored(verdicts[0]["reason"], verdicts[1]["reason"])
            written.setdefault(folder, {})[task] = {"verdicts": verdicts, "final": final,
                                                    "pair": list(pair), "judge": judge}
        for folder, data in written.items():
            path = ROOT / folder / ("judgments-%s-vs-%s@%s.json" % (pair[0], pair[1], judge))
            path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
        n = sum(len(d) for d in written.values())
        print("%-28s %3d tasks judged in both orders · %d incomplete · %d items missing%s" % (
            judge, n, incomplete, len(missing), (" · %d unknown items" % len(unknown)) if unknown else ""))
        if n and copies > 0.1 * n:
            print("   warning: %d of %d second-order reasons copy the first one with A/B swapped; the judge saw "
                  "its earlier verdict (several packets in one chat?), so its two orders are not independent. "
                  "Use one new chat per packet." % (copies, n))
        if missing:
            packets = sorted({m.rsplit("-", 1)[0] for m in missing}, key=lambda p: (p[0], int(p[1:])))
            print("   packets still to do or incomplete: %s" % " ".join(packets))
            status = 1
    return status


def available_judges():
    judges = []
    for _g, folder, _t in SETS:
        for p in (ROOT / folder).glob("judgments-%s-vs-%s*.json" % PAIR):
            m = re.search(r"@(.+)\.json$", p.name)
            name = m.group(1) if m else "opus"
            if name not in judges:
                judges.append(name)
    claude = [j for j in CLAUDE_JUDGES if j in judges]
    return claude + sorted(j for j in judges if j not in claude)


_LETTER_RX = re.compile(r"(?<![A-Za-z])([AB])(?![A-Za-z])")


def mirrored(first: str, second: str) -> bool:
    """True when the second order's reason is the first one with A and B swapped: the judge saw
    its earlier verdict (same chat, or the verdict file) instead of judging the swap afresh."""
    if not first or not second:
        return False
    swapped = _LETTER_RX.sub(lambda m: "B" if m.group(1) == "A" else "A", first)
    return difflib.SequenceMatcher(None, swapped, second).ratio() >= 0.85


def judge_checks(judges):
    """Per judge, over all tasks: both-order and first-order results per group, how often the two
    orders agree, how often the second reason mirrors the first, and how often the shorter answer wins."""
    from bench_stats import load
    a, b = PAIR
    rows = {}
    for j in judges:
        r = {"both": {"g": [0, 0, 0], "t": [0, 0, 0]}, "first": {"g": [0, 0, 0], "t": [0, 0, 0]},
             "tasks": 0, "agree": 0, "mirror": 0, "short": 0, "decisive": 0}
        for group, folder, _t in SETS:
            data = load(ROOT / folder, PAIR, j)
            if not data:
                continue
            outputs = json.loads((ROOT / folder / "outputs.json").read_text(encoding="utf-8"))
            for task, v in data.items():
                fin = (v.get("final") or {}).get("overall")
                vs = v.get("verdicts") or []
                if fin == "error" or len(vs) != 2:
                    continue
                r["tasks"] += 1
                r["both"][group][0 if fin == a else 1 if fin == b else 2] += 1
                first = vs[0].get("overall")
                r["first"][group][0 if first == a else 1 if first == b else 2] += 1
                r["agree"] += vs[0].get("overall") == vs[1].get("overall") and vs[0].get("overall") in PAIR
                r["mirror"] += mirrored(str(vs[0].get("reason", "")), str(vs[1].get("reason", "")))
                lens = {arm: len((outputs.get(task, {}).get(arm) or {}).get("text") or "") for arm in PAIR}
                for x in vs:
                    pick = x.get("overall")
                    if pick in PAIR and lens[a] != lens[b]:
                        r["decisive"] += 1
                        r["short"] += lens[pick] < lens[b if pick == a else a]
        if r["tasks"]:
            rows[j] = r
    return rows


def length_summary():
    shorter, ratios = 0, []
    for _g, folder, _t in SETS:
        outputs = json.loads((ROOT / folder / "outputs.json").read_text(encoding="utf-8"))
        for o in outputs.values():
            if all((o.get(x) or {}).get("text") for x in PAIR):
                la, lb = len(o[PAIR[0]]["text"]), len(o[PAIR[1]]["text"])
                shorter += la < lb
                ratios.append(la / float(lb))
    ratios.sort()
    return shorter, len(ratios), ratios[len(ratios) // 2] if ratios else 0.0


def majority_votes(copilot, independent):
    """Per-task majority of several judges -> win/loss/tie per group, plus the tasks Copilot judges lose."""
    from bench_stats import load
    a, b = PAIR
    groups = [("judge ค่ายอื่นทั้งหมด %d ตัว, ลำดับแรก" % len(copilot), copilot, "first")]
    if independent:
        groups.append(("judge ค่ายอื่นที่สองลำดับเป็นอิสระ %d ตัว, สองลำดับ" % len(independent), independent, "both"))
    groups.append(("Claude (opus, fable, haiku), สองลำดับ", [j for j in ("opus", "fable", "haiku")], "both"))
    rows, losses = [], []
    # tasks not won: by the independent judges over both orders when there are enough of them
    loss_judges, loss_mode = (independent, "both") if len(independent) >= 3 else (copilot, "first")
    for label, judges, mode in groups:
        res = {"g": [0, 0, 0], "t": [0, 0, 0]}
        for group, folder, _t in SETS:
            data = {j: load(ROOT / folder, PAIR, j) for j in judges}
            data = {j: d for j, d in data.items() if d}
            tasks = sorted({t for d in data.values() for t in d})
            for task in tasks:
                votes = []
                for d in data.values():
                    v = d.get(task)
                    if v and len(v.get("verdicts") or []) == 2:
                        votes.append(v["verdicts"][0].get("overall") if mode == "first" else v["final"].get("overall"))
                pa, pb = votes.count(a), votes.count(b)
                need = len(votes) // 2 + 1          # more than half of the judges, ties count as votes
                res[group][0 if pa >= need else 1 if pb >= need else 2] += 1
                if judges is loss_judges and mode == loss_mode and pa < need:
                    losses.append((task, "แพ้" if pb >= need else "ไม่มีเสียงข้างมาก", pa, pb))
        rows.append((label, res))
    return {"rows": rows, "losses": losses}


def _wlt(x):
    return "%d-%d-%d" % tuple(x)


def cmd_report(args) -> int:
    from bench_stats import sign_p
    judges = available_judges()
    copilot = [j for j in judges if j.startswith("copilot-")]
    if not copilot:
        print("no Copilot judgments yet: run export, judge in VS Code, then import", file=sys.stderr)
        return 2
    rows = judge_checks(judges)
    shorter, n_pairs, median_ratio = length_summary()
    parts = ["# judge จากค่ายอื่น (GitHub Copilot)", "",
             "judge ทุกตัวอ่านคำตอบชุดเดียวกัน (%s เทียบ %s) ด้วยเกณฑ์เดียวกับ `bench.py judge` ตัวที่ขึ้นต้นด้วย "
             "`copilot-` ตัดสินผ่าน Copilot Chat ใน VS Code (`tools/bench_copilot.py`) ชุดละไม่เกิน %d ข้อ "
             "ทุกโจทย์ถูกตัดสินสองครั้งโดยสลับตำแหน่ง A/B" % (PAIR[0], PAIR[1], args.batch), "",
             "## สรุปทุก judge", "",
             "- **สองลำดับ:** นับชนะเมื่อการตัดสินทั้งสองครั้งตรงกัน ไม่ตรงนับเสมอ",
             "- **ลำดับแรก:** ใช้แค่การตัดสินในชุดลำดับแรกของแต่ละโจทย์ (g1–g2, t1–t4 · Claude: การเรียกครั้งแรก) "
             "ตำแหน่ง A/B สุ่มไว้แล้ว อคติเรื่องตำแหน่งจึงทำให้ผลแกว่ง แต่ไม่เอียงไปฝั่งใด",
             "- **เหตุผลลอก:** สัดส่วนโจทย์ที่เหตุผลครั้งที่สองคือเหตุผลครั้งแรกแค่สลับ A กับ B "
             "แปลว่า judge เห็นคำตัดสินเดิมของตัวเอง สองลำดับจึงไม่เป็นอิสระต่อกัน",
             "- **เลือกตัวที่สั้นกว่า:** สัดส่วนคำตัดสินที่เลือกคำตอบที่สั้นกว่า", "",
             "| judge | นอกสายเทค สองลำดับ | ทีมเทค สองลำดับ | ลำดับแรก ทั้งหมด (ชนะ-แพ้-เสมอ) | sign test ลำดับแรก | สองลำดับตรงกัน | เหตุผลลอก | เลือกตัวที่สั้นกว่า |",
             "|---|---|---|---|---|---|---|---|"]
    for j in judges:
        r = rows.get(j)
        if not r:
            continue
        first = [r["first"]["g"][k] + r["first"]["t"][k] for k in range(3)]
        g_both = _wlt(r["both"]["g"]) if sum(r["both"]["g"]) else "–"
        t_both = _wlt(r["both"]["t"]) if sum(r["both"]["t"]) else "–"
        parts.append("| %s | %s | %s | %s | p = %.3f | %.0f%% | %.0f%% | %.0f%% |" % (
            j, g_both, t_both, _wlt(first), sign_p(first[0], first[1]),
            100.0 * r["agree"] / r["tasks"], 100.0 * r["mirror"] / r["tasks"],
            100.0 * r["short"] / r["decisive"] if r["decisive"] else 0))
    independent = [j for j in copilot if j in rows and rows[j]["mirror"] <= 0.1 * rows[j]["tasks"]]
    copied = [j for j in copilot if j in rows and j not in independent]
    majority = majority_votes(copilot, independent)
    parts += ["",
              "**ความยาว:** คำตอบของ %s สั้นกว่าใน %d จาก %d โจทย์ (ความยาวมัธยฐาน %.0f%% ของอีกฝั่ง) "
              "judge ที่ชอบคำตอบกระชับจึงเลือก plugin เกือบทุกข้อ ผลของ plugin ส่วนหนึ่งจึงมาจากการตอบสั้นและไม่มีหมายเหตุท้ายร่าง "
              "ซึ่งเกณฑ์ตัดสินนับว่าดี (\"ไม่เติมสิ่งที่ไม่ได้ขอจนเกะกะ\") แต่แยกออกจากความเป็นธรรมชาติของภาษาไม่ได้"
              % (PAIR[0], shorter, n_pairs, 100 * median_ratio), ""]
    if copied:
        parts += ["**สองลำดับไม่เป็นอิสระ:** %s ให้เหตุผลครั้งที่สองแบบลอกครั้งแรกเกิน 10%% ของโจทย์ "
                  "(ตัดสินหลายชุดในแชตเดียว หรือเปิดไฟล์ผลของชุดก่อน) ผลสองลำดับของ judge เหล่านี้จึงสูงเกินจริง "
                  "ให้ดูผลลำดับแรกแทน" % ", ".join("`%s`" % j for j in copied), ""]
    if independent:
        parts += ["judge ที่สองลำดับเป็นอิสระต่อกัน: %s" % ", ".join("`%s`" % j for j in independent), ""]
    parts += ["## เสียงข้างมาก", "",
              "| กลุ่ม judge | นอกสายเทค (ชนะ-แพ้-เสมอ) | ทีมเทค |", "|---|---|---|"]
    for label, res in majority["rows"]:
        parts.append("| %s | %s (p = %.3f) | %s (p = %.3f) |" % (
            label, _wlt(res["g"]), sign_p(res["g"][0], res["g"][1]), _wlt(res["t"]), sign_p(res["t"][0], res["t"][1])))
    if majority["losses"]:
        who = ("judge ค่ายอื่นที่สองลำดับเป็นอิสระ %d ตัว (สองลำดับ)" % len(independent)) if len(independent) >= 3 \
            else ("judge ค่ายอื่นทั้ง %d ตัว (ลำดับแรก)" % len(copilot))
        parts += ["", "เสียงข้างมากคือเกินครึ่งของ judge ในกลุ่ม (เสมอนับเป็นหนึ่งเสียง) โจทย์ที่ %s ไม่ได้ให้ชนะ:" % who, ""]
        parts += ["- `%s` %s (plugin %d · อีกฝั่ง %d)" % (t, res, a, b) for t, res, a, b in majority["losses"]]
    parts.append("")
    tmp = REPORT_PATH.parent / "_stats.md"
    for group in ("g", "t"):
        folders = [f for g, f, _ in SETS if g == group]
        cmd = [sys.executable, str(ROOT / "tools" / "bench_stats.py"), "--pair", ",".join(PAIR),
               "--judges", ",".join(judges), "--out", str(tmp)]
        for f in folders:
            cmd += ["--runs", str(ROOT / f)]
        proc = subprocess.run(cmd, capture_output=True, text=True)
        if proc.returncode != 0 or not tmp.is_file():
            print(proc.stderr[-800:], file=sys.stderr)
            return 1
        body = tmp.read_text(encoding="utf-8").split("\n", 1)[1].strip().replace("\n## ", "\n### ")
        parts += ["## %s: รายละเอียดสองลำดับ" % GROUP_NAMES[group], "",
                  "<details><summary>ตาราง judge, kappa ทุกคู่ และรายโจทย์ (จาก bench_stats.py)</summary>", "",
                  body, "", "</details>", ""]
        tmp.unlink()
    REPORT_PATH.write_text("\n".join(parts).rstrip() + "\n", encoding="utf-8")
    print("wrote", REPORT_PATH)
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    e = sub.add_parser("export", help="write blind packets and the /thai-judge prompt outside the repo")
    e.add_argument("--out", required=True)
    e.add_argument("--batch", type=int, default=8, help="items per packet (default 8)")
    e.set_defaults(func=cmd_export)
    p = sub.add_parser("plan", help="write a model × packet checklist for Copilot Chat")
    p.add_argument("--from", dest="src", required=True, help="judge folder containing packets/")
    p.add_argument("--models", required=True, help="comma-separated model names from Copilot")
    p.add_argument("--out", help="checklist path (default: <judge folder>/RUN-ALL.md)")
    p.set_defaults(func=cmd_plan)
    c = sub.add_parser("cli", help="judge packets with Copilot CLI, one fresh session per model x packet")
    c.add_argument("--from", dest="src", required=True, help="judge folder containing packets/")
    c.add_argument("--models", required=True,
                   help="Copilot CLI model ids, optionally =folder name: gpt-6-astra=astra,gemini-4-argon")
    c.add_argument("--packets", help="comma-separated packets (default: all)")
    c.add_argument("--force", action="store_true", help="judge again even if a verdict file exists")
    c.add_argument("--timeout", type=int, default=900)
    c.add_argument("--copilot", help="path to the copilot executable")
    c.add_argument("--dry-run", action="store_true")
    c.add_argument("extra", nargs="*", help="extra copilot flags after --, e.g. -- --deny-tool shell")
    c.set_defaults(func=cmd_cli)
    i = sub.add_parser("import", help="read verdicts/<model>/*.jsonl into judgments@copilot-<model>.json")
    i.add_argument("--from", dest="src", required=True)
    i.add_argument("--models", help="comma-separated model names to import (default: all)")
    i.set_defaults(func=cmd_import)
    r = sub.add_parser("report", help="all judges side by side -> bench/results/copilot-judge/README.md")
    r.add_argument("--batch", type=int, default=8)
    r.set_defaults(func=cmd_report)
    args = ap.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
