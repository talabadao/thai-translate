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
    prompt = PROMPT_TEMPLATE.format(persona=persona, criteria=criteria)
    (out / ".github" / "prompts" / "thai-judge.prompt.md").write_text(prompt, encoding="utf-8")
    packets = sorted(key["packets"], key=lambda p: (p[0], int(p[1:])))
    (out / "README.md").write_text(GUIDE_TEMPLATE.format(
        packets=" ".join(packets), n=len(packets),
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
description: ตัดสินคำตอบภาษาไทยหนึ่งชุดแบบ blind (thai-native bench)
argument-hint: packet=g1 model=<ชื่อ model ที่เลือกไว้>
agent: agent
---
{persona}

งานนี้มีไฟล์เดียว: อ่าน `packets/${{input:packet}}.md` ในโฟลเดอร์นี้ แล้วตัดสินทุกข้อในไฟล์

{criteria}

กติกา:
- ตัดสินทีละข้อแยกกัน ไม่เทียบข้ามข้อ คำตอบ A กับ B ไม่ได้มาจากคนเดิมทุกข้อ
- อ่านเฉพาะไฟล์ชุดนี้ ห้ามเปิดไฟล์ชุดอื่นหรือโฟลเดอร์ verdicts ห้ามรันคำสั่งใน terminal ห้ามค้นเว็บ
- เขียนผลลงไฟล์ `verdicts/${{input:model}}/${{input:packet}}.jsonl` หนึ่งบรรทัดต่อหนึ่งข้อ ครบทุกข้อตามลำดับในไฟล์ แต่ละบรรทัดเป็น JSON แบบนี้เท่านั้น:
  {{"item":"<รหัสข้อ เช่น g1-01>","natural":"A|B|tie","register":"A|B|tie","terms":"A|B|tie","task":"A|B|tie","overall":"A|B|tie","reason":"<เหตุผลภาษาไทยไม่เกิน 30 คำ>"}}
- ถ้าเขียนไฟล์ไม่ได้ ให้ตอบเป็นบรรทัด JSON เหล่านั้นใน code block เดียวแทน
- เสร็จแล้วตอบในแชตสั้น ๆ ว่าเขียนกี่บรรทัด
"""

GUIDE_TEMPLATE = """# ตัดสิน thai-native bench ด้วย Copilot

โฟลเดอร์นี้มีคำตอบสองแบบต่อโจทย์ (มี plugin กับไม่มี plugin) สลับตำแหน่งไว้แล้ว ไม่มีไฟล์ไหนบอกว่าแบบไหนมาจากไหน

1. เปิดโฟลเดอร์นี้ใน VS Code (File → Open Folder) ไม่ใช่โฟลเดอร์ repo
2. เปิด Copilot Chat เลือกโหมด Agent แล้วเลือก model ที่จะใช้เป็น judge
3. ทำทีละชุด **เปิดแชตใหม่ทุกชุด** (ปุ่ม + หรือ New Chat) แล้วพิมพ์:
   `/thai-judge packet=g1 model=<ชื่อ model>`
4. ตรวจว่ามีไฟล์ `verdicts/<ชื่อ model>/g1.jsonl` แล้วไปชุดถัดไป
5. ใช้ชื่อ model เดิมทุกชุดของ model เดียวกัน เช่น `gpt-6` หรือ `gemini-4-argon`

ถ้าจะเตรียมรายการคำสั่งให้หลาย model พร้อมกัน ให้รันจาก repo:

```bash
python3 tools/bench_copilot.py plan --from <path ของโฟลเดอร์นี้> --models <model-1>,<model-2>
```

คำสั่งนี้สร้าง `RUN-ALL.md` ครบทุก model × packet และทำเครื่องหมาย packet ที่มี verdict แล้ว

ทั้งหมด {n} ชุด
- งานนอกสายเทค: {g}
- งานทีมเทค: {t}

เริ่มจากงานนอกสายเทคก่อนได้ ถ้าโควตาเหลือค่อยทำงานทีมเทค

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
            written.setdefault(folder, {})[task] = {"verdicts": verdicts, "final": final,
                                                    "pair": list(pair), "judge": judge}
        for folder, data in written.items():
            path = ROOT / folder / ("judgments-%s-vs-%s@%s.json" % (pair[0], pair[1], judge))
            path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
        n = sum(len(d) for d in written.values())
        print("%-28s %3d tasks judged in both orders · %d incomplete · %d items missing%s" % (
            judge, n, incomplete, len(missing), (" · %d unknown items" % len(unknown)) if unknown else ""))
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


def cmd_report(args) -> int:
    judges = available_judges()
    copilot = [j for j in judges if j.startswith("copilot-")]
    if not copilot:
        print("no Copilot judgments yet: run export, judge in VS Code, then import", file=sys.stderr)
        return 2
    parts = ["# judge จากค่ายอื่น (GitHub Copilot)", "",
             "judge ทุกตัวอ่านคำตอบชุดเดียวกัน (%s เทียบ %s) ด้วยเกณฑ์เดียวกับ `bench.py judge` "
             "สลับตำแหน่ง A/B สองรอบ นับชนะเมื่อสองรอบตรงกัน ตัวที่ขึ้นต้นด้วย `copilot-` ตัดสินผ่าน Copilot Chat "
             "ใน VS Code (`tools/bench_copilot.py`) ทีละชุด ชุดละไม่เกิน %d ข้อ แชตใหม่ทุกชุด" % (PAIR[0], PAIR[1], args.batch), ""]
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
        parts += ["## %s" % GROUP_NAMES[group], "", body, ""]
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
