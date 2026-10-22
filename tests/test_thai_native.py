"""Unit tests for skills/thai-writing/scripts/thai_native.py (stdlib unittest).

Run: python3 -m unittest discover -s tests -v
"""
import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "thai-writing" / "scripts"))

import thai_native as tn  # noqa: E402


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


class IsolatedConfig(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.old_home = os.environ.get("THAI_NATIVE_HOME")
        os.environ["THAI_NATIVE_HOME"] = self.tmp.name
        self.old_cwd = os.getcwd()
        os.chdir(self.tmp.name)
        for k in list(os.environ):
            if k.startswith("CLAUDE_PLUGIN_OPTION_") or (k.startswith("THAI_NATIVE_") and k != "THAI_NATIVE_HOME"):
                del os.environ[k]

    def tearDown(self):
        os.chdir(self.old_cwd)
        if self.old_home is None:
            os.environ.pop("THAI_NATIVE_HOME", None)
        else:
            os.environ["THAI_NATIVE_HOME"] = self.old_home
        self.tmp.cleanup()


class DataTests(unittest.TestCase):
    def test_check_data_passes(self):
        code, out = run_cli(["check-data"])
        self.assertEqual(code, 0, out)

    def test_glossary_loaded(self):
        rows = tn.load_glossary()
        self.assertGreater(len(rows), 50)
        terms = {r["term"].lower() for r in rows}
        for t in ("deploy", "bug", "merge"):
            self.assertIn(t, terms)

    def test_presets_have_all_registers(self):
        presets = tn.load_presets()
        for r in tn.REGISTERS:
            self.assertIn(r, presets["registers"])


class TermPolicyTests(IsolatedConfig):
    def row(self, **kw):
        base = {"term": "deploy", "policy": "keep_en", "th": "นำขึ้นระบบ", "translit": "ดีพลอย",
                "formal_policy": "th_en", "casual_policy": ""}
        base.update(kw)
        return base

    def test_default_team(self):
        cfg, _, _ = tn.load_config()
        self.assertEqual(tn.resolve_term(self.row(), "team", cfg), ("keep_en", "deploy"))

    def test_formal_override(self):
        cfg, _, _ = tn.load_config()
        self.assertEqual(tn.resolve_term(self.row(), "formal", cfg), ("th_en", "นำขึ้นระบบ (deploy)"))

    def test_global_policy(self):
        cfg, _, _ = tn.load_config({"term_policy": "translate"})
        self.assertEqual(tn.resolve_term(self.row(), "team", cfg)[1], "นำขึ้นระบบ")

    def test_fallback_when_no_thai(self):
        cfg, _, _ = tn.load_config({"term_policy": "translate"})
        self.assertEqual(tn.resolve_term(self.row(th="", translit=""), "team", cfg), ("keep_en", "deploy"))

    def test_user_override(self):
        cfg, _, _ = tn.load_config()
        cfg["term_overrides"] = {"deploy": {"policy": "translit"}}
        self.assertEqual(tn.resolve_term(self.row(), "team", cfg), ("translit", "ดีพลอย"))

    def test_find_terms_english_and_thai(self):
        rows = [self.row(), {"term": "bug", "aliases": "bugs", "policy": "translit", "translit": "บั๊ก",
                             "th": "", "avoid": ""}]
        found = [r["term"] for r in tn.find_terms("พรุ่งนี้ Deploy แล้วค่อยแก้บั๊ก", rows)]
        self.assertEqual(found, ["deploy", "bug"])

    def test_word_boundary(self):
        rows = [{"term": "PR", "aliases": "", "policy": "keep_en", "th": "", "translit": "", "avoid": ""}]
        self.assertEqual(tn.find_terms("improve the process", rows), [])
        self.assertEqual(len(tn.find_terms("ช่วยรีวิว PR หน่อย", rows)), 1)


class ConfigTests(IsolatedConfig):
    def test_set_and_precedence(self):
        run_cli(["config", "set", "register", "casual"])
        cfg, src, _ = tn.load_config()
        self.assertEqual((cfg["register"], src["register"]), ("casual", "user"))
        run_cli(["config", "set", "register", "formal", "--project"])
        cfg, src, _ = tn.load_config()
        self.assertEqual((cfg["register"], src["register"]), ("formal", "project"))
        cfg, src, _ = tn.load_config({"register": "team"})
        self.assertEqual(cfg["register"], "team")

    def test_env_user_config(self):
        os.environ["CLAUDE_PLUGIN_OPTION_PARTICLE"] = "ka"
        try:
            cfg, src, _ = tn.load_config()
        finally:
            del os.environ["CLAUDE_PLUGIN_OPTION_PARTICLE"]
        self.assertEqual(cfg["particle"], "ka")

    def test_invalid_value_ignored(self):
        Path(tn.user_config_path()).parent.mkdir(parents=True, exist_ok=True)
        Path(tn.user_config_path()).write_text(json.dumps({"register": "pirate"}), encoding="utf-8")
        cfg, _, warnings = tn.load_config()
        self.assertEqual(cfg["register"], "auto")
        self.assertTrue(warnings)

    def test_set_term_override(self):
        code, _ = run_cli(["config", "set", "term", "deploy th_en นำขึ้นระบบ"])
        self.assertEqual(code, 0)
        cfg, _, _ = tn.load_config()
        self.assertEqual(cfg["term_overrides"]["deploy"]["policy"], "th_en")

    def test_bad_key_rejected(self):
        code, _ = run_cli(["config", "set", "colour", "red"])
        self.assertEqual(code, 2)


class LintTests(IsolatedConfig):
    def lint(self, text, **cfg_over):
        cfg, _, _ = tn.load_config(cfg_over)
        genre = cfg_over.pop("genre", "") if "genre" in cfg_over else ""
        register = cfg["register"] if cfg["register"] in tn.REGISTERS else "team"
        findings, stats = tn.lint_text(text, cfg, register, genre)
        return {f.rule for f in findings}, findings, stats

    def test_rule_examples_via_check_data(self):
        # check-data verifies each regex rule's bad/good examples
        code, out = run_cli(["check-data"])
        self.assertEqual(code, 0, out)

    def test_passive_and_filler(self):
        ids, _, _ = self.lint("ระบบถูกพัฒนาโดยทีมงานของเรา แล้วทำการ deploy เมื่อวาน")
        self.assertTrue(ids)

    def test_clean_text_has_no_errors(self):
        _, findings, _ = self.lint("ทีมแก้บั๊กหน้า login เสร็จแล้ว เดี๋ยว deploy ขึ้น staging บ่ายนี้ครับ")
        self.assertFalse([f for f in findings if f.severity in ("error", "warn")],
                         [(f.rule, f.message) for f in findings])

    def test_code_and_urls_ignored(self):
        _, findings, _ = self.lint("```\nทำการ x\n```\nดูที่ `ทำการ` หรือ https://example.com/ทำการ")
        self.assertFalse([f for f in findings if f.rule == "TN002"])

    def test_particle_gender(self):
        ids, _, _ = self.lint("เดี๋ยวส่งให้นะคะ", particle="krap")
        self.assertIn("TN-PARTICLE-GENDER", ids)
        ids, _, _ = self.lint("คะแนนรอบนี้ดีขึ้นมาก", particle="krap")
        self.assertNotIn("TN-PARTICLE-GENDER", ids)

    def test_thai_numerals(self):
        ids, _, _ = self.lint("ประชุมวันที่ ๒๓ ตุลาคม")
        self.assertIn("TN-THAI-NUMERALS", ids)

    def test_autofix(self):
        rules = tn.load_patterns()
        fixed, n = tn.apply_autofix("ส่งอีเมล์และลิ้งค์ให้แล้ว", rules)
        self.assertEqual(fixed, "ส่งอีเมลและลิงก์ให้แล้ว")
        self.assertEqual(n, 2)

    def test_json_output(self):
        code, out = run_cli(["lint", "--json", "ระบบถูกพัฒนาโดยทีมงานของเรา"])
        data = json.loads(out)
        self.assertIn("stats", data)


class HookTests(IsolatedConfig):
    PAYLOAD = {"tool_name": "Write", "tool_input": {"file_path": "notes.md",
               "content": "ระบบนี้ถูกพัฒนาโดยทีมงานของเราเป็นเวลาหลายเดือน แล้วจึงทำการ deploy ขึ้น production ในวันศุกร์"}}

    def test_post_hook_reports(self):
        code, out = run_cli(["hook", "post"], stdin_text=json.dumps(self.PAYLOAD))
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data["hookSpecificOutput"]["hookEventName"], "PostToolUse")

    def test_post_hook_ignores_code_files(self):
        payload = dict(self.PAYLOAD, tool_input=dict(self.PAYLOAD["tool_input"], file_path="app.py"))
        code, out = run_cli(["hook", "post"], stdin_text=json.dumps(payload))
        self.assertEqual(out.strip(), "")

    def test_post_hook_off(self):
        run_cli(["config", "set", "file_hook", "off"])
        code, out = run_cli(["hook", "post"], stdin_text=json.dumps(self.PAYLOAD))
        self.assertEqual(out.strip(), "")

    def test_pre_hook_default_off(self):
        code, out = run_cli(["hook", "pre"], stdin_text=json.dumps(self.PAYLOAD))
        self.assertEqual(out.strip(), "")

    def test_bad_json_is_silent(self):
        code, out = run_cli(["hook", "post"], stdin_text="not json")
        self.assertEqual((code, out.strip()), (0, ""))


if __name__ == "__main__":
    unittest.main()
