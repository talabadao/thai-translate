"""tools/bench_copilot.py: blind packets for Copilot judges and the import back into judgments."""
import io
import json
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import bench_copilot as bc  # noqa: E402


class CopilotJudgeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.repo = base / "repo"
        for _g, folder, task_file in [x for r in bc.ROUNDS.values() for x in r["sets"]]:
            (self.repo / folder).mkdir(parents=True, exist_ok=True)
            shutil.copy(ROOT / folder / "outputs.json", self.repo / folder / "outputs.json")
            (self.repo / task_file).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(ROOT / task_file, self.repo / task_file)
        self.old = (bc.ROOT, bc.KEY_PATH, bc.REPORT_PATH, bc.SETS, bc.ROUND)
        bc.ROOT = self.repo
        bc.KEY_PATH = self.repo / "bench/results/copilot-judge/key.json"
        bc.REPORT_PATH = self.repo / "bench/results/copilot-judge/README.md"
        self.judge = base / "judge"

    def tearDown(self):
        bc.ROOT, bc.KEY_PATH, bc.REPORT_PATH, bc.SETS, bc.ROUND = self.old
        self.tmp.cleanup()

    def run_cmd(self, argv):
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            return bc.main(argv)

    def test_export_is_blind_and_splits_orders(self):
        self.assertEqual(self.run_cmd(["export", "--out", str(self.judge)]), 0)
        key = json.loads(bc.KEY_PATH.read_text(encoding="utf-8"))
        text = "".join(p.read_text(encoding="utf-8") for p in (self.judge / "packets").glob("*.md"))
        for name in ("plugin-krap", "base-hint", "outputs.json", "thai-native", "thai_native"):
            self.assertNotIn(name, text)
        self.assertTrue((self.judge / ".github/prompts/thai-judge.prompt.md").is_file())
        # the two orders of one task never share a packet, and A/B are swapped between them
        seen = {}
        for item, info in key["items"].items():
            seen.setdefault((info["folder"], info["task"]), []).append((item.rsplit("-", 1)[0], info["plugin_is"]))
        for orders in seen.values():
            self.assertEqual(len(orders), 2)
            self.assertNotEqual(orders[0][0], orders[1][0])
            self.assertNotEqual(orders[0][1], orders[1][1])

    def test_round_v5_has_its_own_key_and_held_out_packets(self):
        self.assertEqual(self.run_cmd(["--round", "v5", "export", "--out", str(self.judge)]), 0)
        key_path = self.repo / "bench/results/copilot-judge/v5/key.json"
        key = json.loads(key_path.read_text(encoding="utf-8"))
        self.assertFalse((self.repo / "bench/results/copilot-judge/key.json").exists())
        held = {i["task"] for i in key["items"].values() if i["folder"].startswith("bench/results/heldout-")}
        self.assertEqual(len(held), 12)
        self.assertTrue(any(p.startswith("h") for p in key["packets"]))
        guide = (self.judge / "README.md").read_text(encoding="utf-8")
        self.assertIn("--round v5 import", guide)

    def test_export_refuses_a_folder_inside_the_repo(self):
        self.assertEqual(self.run_cmd(["export", "--out", str(self.repo / "judge")]), 2)

    def test_import_maps_letters_back_to_arms(self):
        self.run_cmd(["export", "--out", str(self.judge)])
        key = json.loads(bc.KEY_PATH.read_text(encoding="utf-8"))
        out = self.judge / "verdicts" / "GPT 6"
        out.mkdir(parents=True)
        for packet, items in key["packets"].items():
            lines = [json.dumps({"item": i, "natural": key["items"][i]["plugin_is"], "register": "tie",
                                 "terms": "tie", "task": "tie", "overall": key["items"][i]["plugin_is"],
                                 "reason": "ทดสอบ"}, ensure_ascii=False) for i in items]
            body = "\n".join(lines)
            if packet == "g1":   # pasted from a chat code block
                body = "เขียนแล้ว\n```json\n" + body + "\n```\n"
            (out / ("%s.jsonl" % packet)).write_text(body, encoding="utf-8")
        self.assertEqual(self.run_cmd(["import", "--from", str(self.judge)]), 0)
        for _g, folder, _t in bc.SETS:
            path = self.repo / folder / "judgments-plugin-krap-vs-base-hint@copilot-gpt-6.json"
            data = json.loads(path.read_text(encoding="utf-8"))
            self.assertTrue(data)
            for v in data.values():
                self.assertEqual(v["final"]["overall"], "plugin-krap")
                self.assertEqual(v["final"]["register"], "tie")

    def test_missing_packets_are_reported(self):
        self.run_cmd(["export", "--out", str(self.judge)])
        (self.judge / "verdicts" / "gemini").mkdir(parents=True)
        (self.judge / "verdicts" / "gemini" / "g1.jsonl").write_text(
            '{"item":"g1-01","natural":"A","register":"A","terms":"A","task":"A","overall":"A","reason":"x"}\n',
            encoding="utf-8")
        self.assertEqual(self.run_cmd(["import", "--from", str(self.judge)]), 1)

    def test_import_can_select_one_model(self):
        self.run_cmd(["export", "--out", str(self.judge)])
        key = json.loads(bc.KEY_PATH.read_text(encoding="utf-8"))
        selected = self.judge / "verdicts" / "sol"
        selected.mkdir(parents=True)
        for packet, items in key["packets"].items():
            (selected / (packet + ".jsonl")).write_text(
                "\n".join(json.dumps({"item": item, "overall": "A"}) for item in items), encoding="utf-8")
        (self.judge / "verdicts" / "other").mkdir()

        self.assertEqual(self.run_cmd(["import", "--from", str(self.judge), "--models", "sol"]), 0)
        for _g, folder, _t in bc.SETS:
            self.assertTrue((self.repo / folder / "judgments-plugin-krap-vs-base-hint@copilot-sol.json").is_file())
            self.assertFalse((self.repo / folder / "judgments-plugin-krap-vs-base-hint@copilot-other.json").exists())

    def test_plan_lists_models_and_marks_existing_packets(self):
        (self.judge / "packets").mkdir(parents=True)
        for packet in ("g1", "t1"):
            (self.judge / "packets" / (packet + ".md")).write_text("# packet\n", encoding="utf-8")
        existing = self.judge / "verdicts" / "gpt-6"
        existing.mkdir(parents=True)
        (existing / "g1.jsonl").write_text("{}\n", encoding="utf-8")

        self.assertEqual(self.run_cmd([
            "plan", "--from", str(self.judge), "--models", "gpt-6,luna",
        ]), 0)
        text = (self.judge / "RUN-ALL.md").read_text(encoding="utf-8")
        self.assertIn("- [x] `/thai-judge packet=g1 model=gpt-6`", text)
        self.assertIn("- [ ] `/thai-judge packet=t1 model=gpt-6`", text)
        self.assertIn("- [ ] `/thai-judge packet=g1 model=luna`", text)
        self.assertIn("สถานะตอนสร้างไฟล์: 1/4 commands มีไฟล์ verdict แล้ว", text)

    def test_mirrored_reason_means_the_orders_were_not_independent(self):
        first = "A กระชับตรงตามข้อมูล ส่วน B แต่งวิธีแก้เพิ่มเอง"
        self.assertTrue(bc.mirrored(first, "B กระชับตรงตามข้อมูล ส่วน A แต่งวิธีแก้เพิ่มเอง"))
        self.assertFalse(bc.mirrored(first, "B แจ้งสาเหตุและสถานะครบ ส่วน A เดาวิธีแก้ที่ไม่ได้ยืนยัน"))
        self.assertFalse(bc.mirrored("", "B"))

    def test_import_warns_when_the_second_order_copies_the_first(self):
        self.run_cmd(["export", "--out", str(self.judge)])
        key = json.loads(bc.KEY_PATH.read_text(encoding="utf-8"))
        out = self.judge / "verdicts" / "copycat"
        out.mkdir(parents=True)
        for packet, items in key["packets"].items():
            lines = []
            for i in items:
                letter = key["items"][i]["plugin_is"]
                other = "B" if letter == "A" else "A"
                lines.append(json.dumps({"item": i, "overall": letter, "reason": "%s สั้นกว่าและตรงโจทย์ ส่วน %s เติมหมายเหตุ"
                                         % (letter, other)}, ensure_ascii=False))
            (out / ("%s.jsonl" % packet)).write_text("\n".join(lines), encoding="utf-8")
        buf = io.StringIO()
        with redirect_stdout(buf), redirect_stderr(io.StringIO()):
            bc.main(["import", "--from", str(self.judge)])
        self.assertIn("not independent", buf.getvalue())

    def test_cli_runs_one_fresh_session_per_packet_and_skips_done(self):
        self.run_cmd(["export", "--out", str(self.judge)])
        fake = Path(self.tmp.name) / "copilot"
        fake.write_text(
            "#!/usr/bin/env python3\n"
            "import sys, re, json, os\n"
            "a = sys.argv[1:]\n"
            "assert os.listdir('.') == []\n"
            "for i in re.findall(r'^## ข้อ (\\S+)', a[a.index('-p') + 1], re.M):\n"
            "    print(json.dumps({'item': i, 'overall': 'A', 'reason': a[a.index('--model') + 1]}))\n",
            encoding="utf-8")
        fake.chmod(0o755)
        argv = ["cli", "--from", str(self.judge), "--models", "gpt-6-astra=astra", "--packets", "g1,g3",
                "--copilot", str(fake)]
        self.assertEqual(self.run_cmd(argv), 0)
        g1 = bc.parse_verdicts((self.judge / "verdicts" / "astra" / "g1.jsonl").read_text(encoding="utf-8"))
        self.assertTrue(g1)
        self.assertEqual({v["reason"] for v in g1.values()}, {"gpt-6-astra"})
        (self.judge / "verdicts" / "astra" / "g3.jsonl").write_text("kept\n", encoding="utf-8")
        self.assertEqual(self.run_cmd(argv), 0)    # both exist now: nothing re-judged
        self.assertEqual((self.judge / "verdicts" / "astra" / "g3.jsonl").read_text(encoding="utf-8"), "kept\n")

    def test_parse_ignores_chatter_and_bad_lines(self):
        got = bc.parse_verdicts('ok\n{"item":"t1-01","overall":"B"}\n{"item":"t1-02","overall":"maybe"}\nnot json {')
        self.assertEqual(list(got), ["t1-01"])


if __name__ == "__main__":
    unittest.main()
