"""Unit tests for skills/thai-writing/scripts/thai_learn.py (`thai_native.py learn`).

Every test runs in a temp dir: THAI_NATIVE_HOME points at it and CLAUDE_PLUGIN_DATA is unset,
so learn data lives in <tmp>/learn and personal overlays in <tmp>/config.json, patterns.local.json.

Run: python3 -m unittest discover -s tests -v
"""
import ast
import io
import json
import os
import sys
import tempfile
import time
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "thai-writing" / "scripts"
sys.path.insert(0, str(SCRIPTS))

import thai_native as tn  # noqa: E402
import thai_learn as tl  # noqa: E402

DAY = 86400


def run_cli(argv, stdin_text=None, env=None):
    old_env = dict(os.environ)
    old_stdin = sys.stdin
    if env:
        os.environ.update(env)
    if stdin_text is not None:
        sys.stdin = io.StringIO(stdin_text)
    buf = io.StringIO()
    try:
        with redirect_stdout(buf):
            code = tn.main(argv)
    finally:
        sys.stdin = old_stdin
        os.environ.clear()
        os.environ.update(old_env)
    return code, buf.getvalue()


class LearnCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = Path(self.tmp.name)
        self.saved_env = dict(os.environ)
        for k in list(os.environ):
            if k.startswith(("CLAUDE_PLUGIN_OPTION_", "THAI_NATIVE_")) or k == "CLAUDE_PLUGIN_DATA":
                del os.environ[k]
        os.environ["THAI_NATIVE_HOME"] = self.tmp.name
        self.old_cwd = os.getcwd()
        os.chdir(self.tmp.name)
        tn._PLUGIN_OPTIONS = {}
        tn._PROJECT_START = None

    def tearDown(self):
        os.chdir(self.old_cwd)
        os.environ.clear()
        os.environ.update(self.saved_env)
        self.tmp.cleanup()

    # helpers
    def add(self, draft, final, days_ago=0, genre="jira", register=""):
        return tl.add_pair(draft, final, genre=genre, register=register, ts=time.time() - days_ago * DAY)

    def add_docs(self, draft_tpl, final_tpl, days, genre="jira"):
        """One pair per entry in `days` (days ago); {i} makes every document distinct."""
        for i, d in enumerate(days):
            self.add(draft_tpl.format(i=i), final_tpl.format(i=i), days_ago=d, genre=genre)

    def proposals(self, include_all=False):
        result = tl.mine(include_all=include_all)
        return result["proposals"] + (result.get("candidate_list") or [] if include_all else [])

    def find(self, kind, before=None, include_all=False):
        for p in self.proposals(include_all):
            if p["kind"] == kind and (before is None or p["before"] == before):
                return p
        return None

    DRAFT = "งานชิ้นที่ {i} ผลลัพธ์ออกมาอย่างเป็นรูปธรรมแล้ว เหลือเทสต์ฝั่ง Android อีกนิดหน่อย"
    FINAL = "งานชิ้นที่ {i} ผลลัพธ์ออกมาแล้ว เหลือเทสต์ฝั่ง Android อีกนิดหน่อย"
    PHRASE = "อย่างเป็นรูปธรรม"


class StorageTests(LearnCase):
    def test_data_dir_resolution(self):
        self.assertEqual(tl.data_root(), self.home / "learn")
        os.environ["CLAUDE_PLUGIN_DATA"] = "${CLAUDE_PLUGIN_DATA}"  # unresolved placeholder: ignored
        self.assertEqual(tl.data_root(), self.home / "learn")
        os.environ["CLAUDE_PLUGIN_DATA"] = str(self.home / "pd")
        self.assertEqual(tl.data_root(), self.home / "pd" / "learn")
        code, out = run_cli(["learn", "--data-dir", str(self.home / "skill"), "status", "--json"])
        self.assertEqual(json.loads(out)["data_dir"], str(self.home / "skill" / "learn"))

    def test_add_variants(self):
        draft = self.home / "draft.md"
        final = self.home / "final.md"
        draft.write_text(self.DRAFT.format(i=1), encoding="utf-8")
        final.write_text(self.FINAL.format(i=1), encoding="utf-8")
        code, out = run_cli(["learn", "add", "--draft", str(draft), "--final", str(final), "--genre", "jira"])
        self.assertEqual(code, 0, out)
        self.assertIn("แก้ 1 จุด", out)
        code, _ = run_cli(["learn", "add", "--draft-text", self.DRAFT.format(i=2), "--final-text", self.FINAL.format(i=2)])
        self.assertEqual(code, 0)
        payload = {"draft": self.DRAFT.format(i=3), "final": self.FINAL.format(i=3), "genre": "chat", "ts": "2026-10-20"}
        code, _ = run_cli(["learn", "add"], stdin_text=json.dumps(payload, ensure_ascii=False))
        self.assertEqual(code, 0)
        code, _ = run_cli(["learn", "add", "--genre", "email"],
                          stdin_text=self.DRAFT.format(i=4) + "\n<<<FINAL>>>\n" + self.FINAL.format(i=4) + "\n")
        self.assertEqual(code, 0)
        pairs = tl.load_pairs()
        self.assertEqual(len(pairs), 4)
        self.assertEqual(pairs[3]["final"], self.FINAL.format(i=4))
        self.assertEqual(pairs[2]["genre"], "chat")
        self.assertEqual(pairs[3]["register"], "business")  # from the email genre default
        # the same draft again replaces its pair instead of counting twice
        run_cli(["learn", "add", "--draft-text", self.DRAFT.format(i=2), "--final-text", self.DRAFT.format(i=2)])
        self.assertEqual(len(tl.load_pairs()), 4)
        # bad input: no Thai in the draft, unknown genre
        self.assertEqual(run_cli(["learn", "add", "--draft-text", "hello", "--final-text", "hi"])[0], 2)
        self.assertEqual(run_cli(["learn", "add", "--genre", "slack", "--draft-text", "ทดสอบ", "--final-text", "x"])[0], 2)

    def test_prune_on_write(self):
        self.add(self.DRAFT.format(i=1), self.FINAL.format(i=1), days_ago=61)
        self.add(self.DRAFT.format(i=2), self.FINAL.format(i=2), days_ago=59)
        self.assertEqual([p["final"] for p in tl.load_pairs()], [self.FINAL.format(i=2)])
        target = self.home / "a.md"
        target.write_text(self.DRAFT.format(i=1), encoding="utf-8")
        tl.save_snapshot(target, self.DRAFT.format(i=1), ts=time.time() - 31 * DAY)
        self.assertEqual(list(tl.iter_snapshots()), [])

    def test_forget(self):
        self.add(self.DRAFT.format(i=1), self.FINAL.format(i=1))
        run_cli(["config", "set", "particle", "krap"])
        self.assertTrue((self.home / "learn").is_dir())
        code, out = run_cli(["learn", "forget"])
        self.assertEqual(code, 0)
        self.assertFalse((self.home / "learn").exists())
        self.assertEqual(tn.load_config()[0]["particle"], "krap")  # accepted settings stay
        self.assertIn("ไม่มีข้อมูล", run_cli(["learn", "forget"])[1])

    def test_no_network_code(self):
        tree = ast.parse((SCRIPTS / "thai_learn.py").read_text(encoding="utf-8"))
        names = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names.update(a.name.split(".")[0] for a in node.names)
            elif isinstance(node, ast.ImportFrom):
                names.add((node.module or "").split(".")[0])
        self.assertFalse(names & {"socket", "urllib", "http", "requests", "ssl", "ftplib", "smtplib"}, names)


class DiffTests(LearnCase):
    def test_units_keep_marks_with_consonant(self):
        units = [u[2] for u in tl._units("น้ำ กี่ deploy-v2 3.5%")]
        self.assertEqual(units, ["น้ำ", " ", "กี่", " ", "deploy", "-", "v2", " ", "3.5", "%"])

    def test_small_gaps_merge_into_one_edit(self):
        edits, distance = tl.extract_edits("ทีมจะดำเนินการแก้ไขบั๊กพรุ่งนี้", "ทีมจะแก้บั๊กพรุ่งนี้")
        self.assertEqual([(e["before"], e["after"]) for e in edits], [("ดำเนินการแก้ไข", "แก้")])
        self.assertGreater(distance, 0)
        self.assertEqual(tl.extract_edits("ไม่ได้แก้อะไรเลย", "ไม่ได้แก้อะไรเลย"), ([], 0.0))

    def test_regions_rebuild_final(self):
        # applying every region's final text to the draft must give back the final text exactly
        import random
        rnd = random.Random(7)
        words = "ทีม แก้ บั๊ก หน้า login แล้ว ผลลัพธ์ อย่างเป็นรูปธรรม เทสต์ Android ครับ deploy ทำการ".split()
        for _ in range(150):
            draft = " ".join(rnd.choice(words) for _ in range(rnd.randint(1, 40)))
            chars = list(draft)
            for _ in range(rnd.randint(0, 5)):
                i = rnd.randrange(len(chars) + 1)
                if rnd.random() < 0.5 and chars:
                    del chars[min(i, len(chars) - 1)]
                else:
                    chars.insert(i, rnd.choice("กข ab\n"))
            final = "".join(chars)
            regions, matched = tl._diff(draft, final)
            out, pos = [], 0
            for a1, a2, b1, b2 in sorted(regions):
                out += [draft[pos:a1], final[b1:b2]]
                pos = a2
            self.assertEqual("".join(out) + draft[pos:], final, (draft, final))
            self.assertLessEqual(matched, min(len(draft), len(final)))
        long_line = " ".join(words * 800)  # one 60 KB paragraph: no "rewrite" fallback for a small edit
        edits, distance = tl.extract_edits(long_line, long_line.replace("ทำการ ", "", 2))
        self.assertEqual(len(edits), 2)
        self.assertLess(distance, 0.01)

    def test_term_finder_matches_find_terms(self):
        rows = tn.load_glossary()
        finder = tl.TermFinder(rows)
        for text in ("เราจะทำการปรับใช้ระบบ", "deploy ขึ้น staging แล้วเปิด PR", "เพิ่มคอลัมน์ในตาราง", "", "ฐานข้อมูล API"):
            self.assertEqual([r["term"] for r in finder.find(text)], [r["term"] for r in tn.find_terms(text, rows)])

    def test_code_is_not_an_edit(self):
        edits, _ = tl.extract_edits("แก้แล้ว `ทำการ x` ครับ", "แก้แล้ว `ทำการ yz` ครับ")
        self.assertTrue(all(tl._alnum(e["before"]) == tl._alnum(e["after"]) for e in edits))

    def test_classify(self):
        cfg, _, _ = tn.load_config()
        rows = tn.load_glossary()

        def kinds(draft, final):
            return [tl.classify(e, rows, cfg, "team")["kind"] for e in tl.extract_edits(draft, final)[0]]
        self.assertEqual(kinds("แก้bugแล้ว", "แก้ bug แล้ว"), ["punct", "punct"])
        self.assertEqual(kinds("รับทราบค่ะ", "รับทราบครับ"), ["particle"])
        self.assertEqual(kinds("คุณเปิด PR ได้เลย", "เปิด PR ได้เลย"), ["note"])
        self.assertEqual(kinds("ผลออกมาอย่างเป็นรูปธรรมแล้ว", "ผลออกมาแล้ว"), ["delete"])
        self.assertEqual(kinds("ฝากตรวจทานอีกรอบ", "ฝากดูอีกรอบ"), ["replace"])
        self.assertEqual(kinds("เราจะทำการปรับใช้ระบบ", "เราจะ deploy ระบบ"), ["term-ok"])  # glossary says keep_en
        self.assertEqual(kinds("ทำการ test ระบบแล้ว", "เทสต์ระบบแล้ว"), ["term"])


class MineTests(LearnCase):
    def test_thresholds_docs_and_days(self):
        self.add_docs(self.DRAFT, self.FINAL, [0, 0])
        self.assertIsNone(self.find("delete", self.PHRASE))
        self.assertEqual(self.find("delete", self.PHRASE, include_all=True)["edit_docs"], 2)
        self.add_docs(self.DRAFT.replace("{i}", "{i}b"), self.FINAL.replace("{i}", "{i}b"), [0])
        p = self.find("delete", self.PHRASE, include_all=True)
        self.assertEqual((p["edit_docs"], p["days"], p["eligible"]), (3, 1, False))  # 3 docs, 1 day
        self.add_docs(self.DRAFT.replace("{i}", "{i}c"), self.FINAL.replace("{i}", "{i}c"), [2])
        p = self.find("delete", self.PHRASE)
        self.assertIsNotNone(p)
        self.assertEqual(p["evidence_th"], "แก้ 4 จาก 4 เอกสาร ใน 2 วัน")
        self.assertEqual(p["action"], "lint_rule")
        self.assertEqual(p, self.find("delete", self.PHRASE))  # stable id and content

    def test_unedited_drafts_lower_the_rate(self):
        self.add_docs(self.DRAFT, self.FINAL, [0, 1, 2])
        self.assertIsNotNone(self.find("delete", self.PHRASE))
        for i in range(3):  # the phrase left alone in 3 other drafts
            text = "เอกสารที่ %d ผลออกมาอย่างเป็นรูปธรรมตามแผน ทีมพอใจ" % i
            self.add(text, text, days_ago=1)
        self.assertIsNone(self.find("delete", self.PHRASE))
        p = self.find("delete", self.PHRASE, include_all=True)
        self.assertEqual((p["edit_docs"], p["seen_docs"]), (3, 6))
        self.assertLess(p["wilson_lower"], 0.5)

    def test_wilson(self):
        self.assertGreaterEqual(tl.wilson(3, 3)[0], 0.5)    # §4.3: 3/3 passes at z = 1.645
        self.assertLess(tl.wilson(2, 2)[0], 0.5)
        self.assertGreaterEqual(tl.wilson(8, 10)[0], 0.5)
        self.assertLess(tl.wilson(7, 10)[0], 0.5)

    def test_core_rule_already_covers(self):
        self.add_docs("งาน {i} ทีมจะดำเนินการแก้ไขบั๊กพรุ่งนี้", "งาน {i} ทีมจะแก้บั๊กพรุ่งนี้", [0, 1, 2])
        result = tl.mine()
        self.assertFalse([p for p in result["proposals"] if p["kind"] == "replace"])
        self.assertTrue(result["covered_by_rules"])

    def test_glossary_form_restored_is_not_proposed(self):
        self.add_docs("รอบ {i} เราจะทำการปรับใช้ระบบใหม่คืนนี้", "รอบ {i} เราจะ deploy ระบบใหม่คืนนี้", [0, 1, 2])
        self.assertFalse([p for p in self.proposals(True) if p["kind"] == "term"])


class ApplyTests(LearnCase):
    def test_apply_term_override_for_that_register(self):
        self.add_docs("งาน {i} ทำการ test ระบบแล้วไม่เจอปัญหา", "งาน {i} เทสต์ระบบแล้วไม่เจอปัญหา", [0, 1, 2], genre="chat")
        p = self.find("term")
        self.assertEqual((p["change"]["term"], p["change"]["policy"], p["change"]["bucket"]), ("test", "translit", "team"))
        code, out = run_cli(["learn", "apply", p["id"]])
        self.assertEqual(code, 0, out)
        cfg, _, _ = tn.load_config()
        self.assertEqual(cfg["term_overrides"]["test"], {"team_policy": "translit"})
        row = next(r for r in tn.load_glossary() if r["term"] == "test")
        self.assertEqual(tn.resolve_term(row, "team", cfg), ("translit", "เทสต์"))
        self.assertNotEqual(tn.resolve_term(row, "formal", cfg)[0], "translit")  # other registers unchanged
        self.assertIsNone(self.find("term"))
        self.assertIn("ตัดสินไปแล้ว", run_cli(["learn", "apply", p["id"]])[1])

    def test_set_term_override_helper(self):
        data = tn.set_term_override({}, "Deploy", "th_en", "นำขึ้นระบบ")
        self.assertEqual(data["term_overrides"]["deploy"], {"policy": "th_en", "th": "นำขึ้นระบบ"})
        tn.set_term_override(data, "deploy", "keep_en", bucket="team")
        self.assertEqual(data["term_overrides"]["deploy"],
                         {"policy": "th_en", "th": "นำขึ้นระบบ", "team_policy": "keep_en"})
        self.assertEqual(tn.set_term_override({}, "bug", "translit")["term_overrides"]["bug"], "translit")

    def test_apply_local_rule_affects_lint(self):
        text = "สรุปแล้วผลลัพธ์ออกมาอย่างเป็นรูปธรรมแล้ว"
        cfg, _, _ = tn.load_config()
        self.assertFalse([f for f in tn.lint_text(text, cfg, "team")[0] if f.rule.startswith("L-")])
        self.add_docs(self.DRAFT, self.FINAL, [0, 1, 2])
        p = self.find("delete", self.PHRASE)
        code, out = run_cli(["learn", "apply", p["id"]])
        self.assertEqual(code, 0, out)
        local = json.loads((self.home / "patterns.local.json").read_text(encoding="utf-8"))
        rule = local["rules"][0]
        self.assertEqual((rule["id"], rule["severity"]), ("L-" + p["id"], "info"))
        self.assertTrue(rule["examples"]["bad"] and rule["examples"]["good"])
        findings = [f for f in tn.lint_text(text, cfg, "team")[0] if f.rule == rule["id"]]
        self.assertEqual(len(findings), 1)
        code, out = run_cli(["check-data"])
        self.assertEqual(code, 0, out)
        self.assertIn("1 local", out)

    def test_bad_local_rules(self):
        path = self.home / "patterns.local.json"
        rules = [{"id": "L-1", "category": "ai-ism", "severity": "info", "message": "m", "pattern": "(unclosed"},
                 {"id": "TR01", "category": "ai-ism", "severity": "info", "message": "m", "pattern": "ซ้ำ"},
                 {"id": "L-2", "category": "ai-ism", "severity": "info", "message": "m", "pattern": "ผลงานเด่น",
                  "examples": {"bad": ["ผลงานเด่นมาก"], "good": ["ผลงานเด่น"]}}]
        path.write_text(json.dumps({"rules": rules}, ensure_ascii=False), encoding="utf-8")
        ids = [r["id"] for r in tn.load_patterns() if r.get("source") == "local"]
        self.assertEqual(ids, ["L-2"])  # bad regex and the clash with a core id are skipped
        code, out = run_cli(["check-data"])
        self.assertEqual(code, 1)
        self.assertIn("bad regex", out)
        self.assertIn("'TR01'", out)
        self.assertIn("false positive", out)
        path.write_text("{not json", encoding="utf-8")
        self.assertEqual([r for r in tn.load_patterns() if r.get("source") == "local"], [])
        self.assertEqual(run_cli(["check-data"])[0], 1)

    def test_reject_hides_proposal(self):
        self.add_docs(self.DRAFT, self.FINAL, [0, 1, 2])
        p = self.find("delete", self.PHRASE)
        code, out = run_cli(["learn", "reject", p["id"]])
        self.assertEqual(code, 0, out)
        self.assertIsNone(self.find("delete", self.PHRASE, include_all=True))
        self.assertEqual(tl.load_decisions()[p["id"]]["decision"], "rejected")
        code, out = run_cli(["learn", "apply", p["id"]])
        self.assertIn("ตัดสินไปแล้ว", out)
        self.assertFalse((self.home / "patterns.local.json").exists())
        self.assertEqual(run_cli(["learn", "reject", "deadbeef"])[0], 1)

    def test_particle_swap_proposes_config(self):
        self.add_docs("รับทราบค่ะ งาน {i} เดี๋ยวแก้หน้า login ให้เสร็จวันนี้ค่ะ",
                      "รับทราบครับ งาน {i} เดี๋ยวแก้หน้า login ให้เสร็จวันนี้ครับ", [0, 1, 3], genre="chat")
        p = self.find("particle")
        self.assertEqual(p["change"], {"key": "particle", "value": "krap"})
        self.assertEqual(run_cli(["learn", "apply", p["id"]])[0], 0)
        self.assertEqual(tn.load_config()[0]["particle"], "krap")

    def test_apply_needs_threshold(self):
        self.add_docs(self.DRAFT, self.FINAL, [0])
        p = self.find("delete", self.PHRASE, include_all=True)
        code, out = run_cli(["learn", "apply", p["id"]])
        self.assertEqual(code, 1)
        self.assertIn("ยังไม่ผ่านเกณฑ์", out)


class CaptureTests(LearnCase):
    TEXT = ("# บันทึกงาน\nสัปดาห์นี้ทีมแก้บั๊กหน้า login เสร็จแล้ว ผลลัพธ์ออกมาอย่างเป็นรูปธรรมแล้ว "
            "เหลือเทสต์ฝั่ง Android อีกนิดหน่อยก่อนปล่อยเวอร์ชันใหม่\n")
    LINT_TEXT = "ระบบนี้ถูกพัฒนาโดยทีมงานของเราเป็นเวลาหลายเดือน แล้วจึงทำการ deploy ขึ้น production ในวันศุกร์"

    def write_file(self, name="notes.md", text=None):
        path = self.home / name
        path.write_text(self.TEXT if text is None else text, encoding="utf-8")
        return path

    def hook(self, path, content="x", env=None):
        payload = {"tool_name": "Write", "cwd": self.tmp.name,
                   "tool_input": {"file_path": str(path), "content": content}}
        return run_cli(["hook", "post"], stdin_text=json.dumps(payload, ensure_ascii=False), env=env)

    def test_capture_only_when_learn_on(self):
        path = self.write_file()
        self.assertEqual(self.hook(path), (0, ""))
        self.assertFalse((self.home / "learn").exists())
        run_cli(["config", "set", "learn", "on"])
        self.assertEqual(self.hook(path), (0, ""))
        snaps = list(tl.iter_snapshots())
        self.assertEqual(len(snaps), 1)
        self.assertEqual(snaps[0][1]["text"], self.TEXT)
        # relative path resolved against the payload cwd
        rel = self.write_file("other.md")
        self.hook(rel.name)
        self.assertEqual(len(list(tl.iter_snapshots())), 2)

    def test_capture_filters(self):
        run_cli(["config", "set", "learn", "on"])
        self.hook(self.write_file("app.py"))                      # not a text extension
        self.hook(self.write_file("short.md", "สั้นมาก ok"))     # fewer than 50 Thai letters
        self.hook(self.home / "missing.md")                       # no such file
        self.assertEqual(list(tl.iter_snapshots()), [])

    def test_capture_never_changes_hook_output_or_fails(self):
        path = self.write_file()
        _, off_out = self.hook(path, content=self.LINT_TEXT)
        run_cli(["config", "set", "learn", "on"])
        code, on_out = self.hook(path, content=self.LINT_TEXT)
        self.assertEqual((code, on_out), (0, off_out))
        self.assertIn("PostToolUse", on_out)
        broken = self.home / "not-a-dir"
        broken.write_text("x", encoding="utf-8")
        code, out = self.hook(path, content=self.LINT_TEXT, env={"CLAUDE_PLUGIN_DATA": str(broken)})
        self.assertEqual((code, out), (0, off_out))
        run_cli(["config", "set", "file_hook", "off"])           # lint off, capture still on
        self.assertEqual(self.hook(path, content=self.LINT_TEXT), (0, ""))
        self.assertTrue(list(tl.iter_snapshots()))

    def test_project_config_cannot_enable_capture(self):
        proj = self.home / ".thai-native"
        proj.mkdir()
        (proj / "config.json").write_text('{"learn": "on"}', encoding="utf-8")
        self.hook(self.write_file())
        self.assertEqual(list(tl.iter_snapshots()), [])
        self.assertTrue(json.loads(run_cli(["learn", "status", "--json"])[1])["project_setting_ignored"])

    def test_env_cannot_enable_capture(self):
        # a repo's .claude/settings.json can set env vars: they must not switch capture on
        self.hook(self.write_file(), env={"THAI_NATIVE_LEARN": "on", "CLAUDE_PLUGIN_OPTION_LEARN": "on"})
        self.assertEqual(list(tl.iter_snapshots()), [])

    def test_project_can_turn_capture_off(self):
        run_cli(["config", "set", "learn", "on"])
        proj = self.home / ".thai-native"
        proj.mkdir()
        (proj / "config.json").write_text('{"learn": "off"}', encoding="utf-8")
        self.hook(self.write_file())
        self.assertEqual(list(tl.iter_snapshots()), [])
        info = json.loads(run_cli(["learn", "status", "--json"])[1])
        self.assertTrue(info["project_turned_off"])
        self.assertFalse(info["project_setting_ignored"])

    def test_scan_records_each_user_change_once(self):
        run_cli(["config", "set", "learn", "on"])
        path = self.write_file()
        self.hook(path)
        self.assertEqual(tl.scan(), [])                           # unchanged
        path.write_text(self.TEXT.replace("อย่างเป็นรูปธรรม", ""), encoding="utf-8")
        self.assertEqual(json.loads(run_cli(["learn", "status", "--json"])[1])["pending_scan"], 1)
        first = tl.scan()
        self.assertEqual(len(first), 1)
        self.assertEqual(tl.scan(), [])                           # same change: not recorded again
        pair = tl.load_pairs()[0]
        self.assertEqual((pair["draft"], pair["source"]), (self.TEXT, "scan"))
        path.write_text(self.TEXT.replace("อย่างเป็นรูปธรรม", "").replace("อีกนิดหน่อย", "นิดหน่อย"), encoding="utf-8")
        self.assertEqual(tl.scan(), first)                        # a newer edit replaces the pair
        self.assertEqual(len(tl.load_pairs()), 1)
        self.assertIn("นิดหน่อยก่อน", tl.load_pairs()[0]["final"])
        path.unlink()
        self.assertEqual(tl.scan(), [])                           # deleted file: nothing to compare


class StatsTests(LearnCase):
    def test_stats(self):
        draft = "งาน {i} เราจะทำการ deploy คืนนี้ แล้วแจ้งในกลุ่มอีกที"
        self.add(draft.format(i=1), "งาน 1 เราจะ deploy คืนนี้ แล้วแจ้งในกลุ่มอีกที", genre="chat")
        self.add(draft.format(i=2), "งาน 2 เราจะทำการ deploy คืนนี้ แล้วแจ้งในกลุ่มอีกครั้ง", genre="chat")
        self.add("อีเมล 3 ทุกอย่างเรียบร้อยดี", "อีเมล 3 ทุกอย่างเรียบร้อยดี", genre="email")
        code, out = run_cli(["learn", "stats", "--json"])
        self.assertEqual(code, 0)
        info = json.loads(out)
        self.assertEqual((info["pairs"], info["edited_pairs"]), (3, 2))
        self.assertEqual(info["genres"]["email"]["median_edit"], 0.0)
        self.assertGreater(info["genres"]["chat"]["median_edit"], 0)
        tr04 = next(r for r in info["lint_acceptance"] if r["rule"] == "TR04")
        self.assertEqual((tr04["flagged"], tr04["changed"]), (2, 1))
        self.assertEqual(run_cli(["learn", "stats"])[0], 0)
        self.assertEqual(run_cli(["learn"])[0], 0)                # no action: status


if __name__ == "__main__":
    unittest.main()
