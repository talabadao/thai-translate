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
        tn._PLUGIN_OPTIONS = {}  # set by main() from --plugin-option; must not leak between tests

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

    def test_business_register_keeps_team_terms(self):
        # terms follow the reader: email, slides and docs for tech readers keep the team's terms
        cfg, _, _ = tn.load_config()
        self.assertEqual(tn.resolve_term(self.row(), "business", cfg), ("keep_en", "deploy"))
        self.assertEqual(tn.term_bucket("business"), "team")
        self.assertEqual(tn.register_bucket("business"), "formal")  # style rules stay formal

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

    def test_overlay_row_beats_global_policy(self):
        cfg, _, _ = tn.load_config({"term_policy": "translate"})
        row = self.row(policy="keep_en", source="/team/.thai-native/glossary.csv")
        self.assertEqual(tn.resolve_term(row, "team", cfg), ("keep_en", "deploy"))

    def test_short_thai_substring_not_matched(self):
        rows = [{"term": "call", "aliases": "", "policy": "translit", "th": "", "translit": "คอล", "avoid": ""}]
        self.assertEqual(tn.find_terms("เพิ่มคอลัมน์ในตาราง", rows), [])

    def test_word_boundary(self):
        rows = [{"term": "PR", "aliases": "", "policy": "keep_en", "th": "", "translit": "", "avoid": ""}]
        self.assertEqual(tn.find_terms("improve the process", rows), [])
        self.assertEqual(len(tn.find_terms("ช่วยรีวิว PR หน่อย", rows)), 1)


class WeekdayDateTests(IsolatedConfig):
    def mc11(self, text):
        f, _ = tn.lint_text(text, dict(tn.DEFAULTS), "team", "")
        return [x.message for x in f if x.rule == "MC11"]

    def test_wrong_weekday_is_reported_with_the_nearest_date(self):
        msgs = self.mc11("ปิดปรับปรุงวันเสาร์ที่ 1 พ.ย. 2569 เวลา 22.00 น.")
        self.assertEqual(len(msgs), 1)
        self.assertIn("วันอาทิตย์", msgs[0])
        self.assertIn("31 ต.ค.", msgs[0])

    def test_correct_dates_and_month_abbreviations_pass(self):
        for text in ("เสร็จ พฤ. 29 ต.ค. 2569", "วันอาทิตย์ที่ 8 พฤศจิกายน 2569", "พ.ย. 2569 ทั้งเดือน",
                     "ประชุม พ. 28 ต.ค. 2569 · 14:00", "Saturday 7 Nov 2026"):
            self.assertEqual(self.mc11(text), [], text)

    def test_ce_year(self):
        self.assertEqual(len(self.mc11("วันเสาร์ที่ 1 พฤศจิกายน 2026")), 1)


class TermsDomainTests(IsolatedConfig):
    def test_domain_lists_all_terms_without_text(self):
        code, out = run_cli(["terms", "--domain", "mobile"])
        self.assertEqual(code, 0)
        self.assertIn("crash", out)
        self.assertNotIn("smoke test", out)
        self.assertGreater(out.count("\n- "), 20)

    def test_domain_filters_text_matches(self):
        code, out = run_cli(["terms", "--domain", "qa", "รัน smoke test บน emulator"])
        self.assertIn("smoke test", out)
        self.assertNotIn("emulator", out)

    def test_time_is_not_the_pm_term(self):
        code, out = run_cli(["terms", "deploy at 2 PM"])
        self.assertNotIn("- PM", out)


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

    def test_plugin_option_layer(self):
        # SKILL.md passes userConfig as --plugin-option 'particle=${user_config.particle}':
        # substituted when the user set it, a literal placeholder when not
        code, out = run_cli(["context", "--plugin-option", "particle=ka", "--plugin-option", "register=team"])
        self.assertEqual(code, 0)
        self.assertIn("register=team particle=ka", out)
        code, out = run_cli(["context", "--plugin-option", "particle=${user_config.particle}"])
        self.assertIn("particle=auto", out)
        self.assertNotIn("warning", out)
        run_cli(["config", "set", "particle", "krap"])  # the config file wins over userConfig
        code, out = run_cli(["context", "--plugin-option", "particle=ka"])
        self.assertIn("particle=krap", out)

    def test_non_string_term_override_does_not_crash(self):
        cfg, _, _ = tn.load_config()
        cfg["term_overrides"] = {"deploy": {"policy": "translate", "th": 5}, "bug": {"policy": 7}}
        row = {"term": "deploy", "policy": "keep_en", "th": "นำขึ้นระบบ", "translit": ""}
        self.assertEqual(tn.resolve_term(row, "team", cfg), ("translate", "นำขึ้นระบบ"))
        tn.lint_text("แก้บั๊กแล้ว เดี๋ยว deploy ขึ้น staging บ่ายนี้", cfg, "team", "")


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
        self.assertFalse([f for f in findings if f.rule == "TR04"])

    def test_bad_blocks_skipped(self):
        # <bad> must be masked before the generic HTML-tag mask blanks its tags
        text = ("ตัวอย่างที่ไม่ควรเขียน\n<bad>\nเราจะทำการ deploy คืนนี้\nระบบถูกพัฒนาโดยทีม A\n</bad>\n"
                "❌ ทำการทดสอบแล้ว\nเขียนแบบนี้แทน: คืนนี้ deploy")
        ids, _, _ = self.lint(text)
        self.assertFalse(ids & {"TR01", "TR04"}, ids)
        masked = tn.mask_non_prose(text)
        self.assertEqual(len(masked), len(text))
        self.assertNotIn("ทำการ", masked)
        # a quoted `<bad>` mention must not open a block that swallows the rest of the text
        ids, _, _ = self.lint("ครอบด้วย `<bad>` แล้วปิดด้วย `</bad>`\nเราจะทำการ deploy คืนนี้")
        self.assertIn("TR04", ids)

    def test_particle_gender(self):
        ids, _, _ = self.lint("เดี๋ยวส่งให้นะคะ", particle="krap")
        self.assertIn("RG01", ids)
        ids, _, _ = self.lint("คะแนนรอบนี้ดีขึ้นมาก", particle="krap")
        self.assertNotIn("RG01", ids)

    def test_thai_numerals(self):
        ids, _, _ = self.lint("ประชุมวันที่ ๒๓ ตุลาคม")
        self.assertIn("MC01", ids)

    def test_autofix(self):
        rules = tn.load_patterns()
        fixed, n = tn.apply_autofix("ส่งอีเมล์และลิ้งค์ให้แล้ว", rules)
        self.assertEqual(fixed, "ส่งอีเมลและลิงก์ให้แล้ว")
        self.assertEqual(n, 2)

    def test_autofix_spelling_map_respects_skip_and_code(self):
        rules = tn.load_patterns()
        text = "ตามกฏบริษัท ปรากฏว่าแก้แล้ว ฝากด้วยนะค่ะ\n```\nlabel = \"อีเมล์\"\n```"
        fixed, n = tn.apply_autofix(text, rules)
        self.assertIn("ตามกฎบริษัท", fixed)
        self.assertIn("ปรากฏว่า", fixed)      # correct word containing a key is untouched
        self.assertIn("นะคะ", fixed)
        self.assertIn("\"อีเมล์\"", fixed)     # code is not rewritten by the spelling map
        self.assertEqual(n, 2)

    def test_question_particle_autofix(self):
        fixed, _ = tn.apply_autofix("สะดวกไหมค่ะ ขอบคุณคะ เป็นผ้าไหมค่ะ", tn.load_patterns())
        self.assertEqual(fixed, "สะดวกไหมคะ ขอบคุณค่ะ เป็นผ้าไหมค่ะ")

    def test_regex_autofix_leaves_code_untouched(self):
        text = ("สะดวกไหมค่ะ ฝากด้วยนะค่ะ\n```js\nexpect(msg).toBe(\"สะดวกไหมค่ะ ฝากด้วยนะค่ะ\")\n```\n"
                "ข้อความ `ขอบคุณคะ` ใน test ขอบคุณคะ")
        fixed, n = tn.apply_autofix(text, tn.load_patterns())
        self.assertTrue(fixed.startswith("สะดวกไหมคะ ฝากด้วยนะคะ\n"))
        self.assertIn("toBe(\"สะดวกไหมค่ะ ฝากด้วยนะค่ะ\")", fixed)
        self.assertIn("`ขอบคุณคะ`", fixed)
        self.assertTrue(fixed.endswith("ใน test ขอบคุณค่ะ"))
        self.assertEqual(n, 3)

    def test_fix_write_keeps_line_endings(self):
        for nl in ("\r\n", "\n"):
            path = Path(self.tmp.name) / "note.md"
            path.write_bytes(("หัวข้อ" + nl + "ส่งอีเมล์ให้แล้ว" + nl).encode("utf-8"))
            code, _ = run_cli(["lint", "--fix", "--write", "--file", str(path)])
            self.assertEqual(code, 0)
            self.assertEqual(path.read_bytes().decode("utf-8"), "หัวข้อ" + nl + "ส่งอีเมลให้แล้ว" + nl)

    def test_pathological_input_is_linear(self):
        # unclosed <bad>, unclosed link targets and long Latin runs used to rescan the text
        # from every position (O(n^2): ~30 s for 200 KB); the hook has a 15 s timeout
        import time
        cfg, _, _ = tn.load_config()
        for text in ("[x](" * 50000, "<bad>" * 40000, "ก " + "a" * 200000, "ก " + "1" * 200000):
            start = time.time()
            tn.lint_text(text, cfg, "team", "")
            self.assertLess(time.time() - start, 3, text[:12])
        ids, _, _ = self.lint("แก้bugแล้ว ส่งPRให้แล้ว")  # MC02 still finds both spacing issues
        self.assertIn("MC02", ids)
        masked = tn.mask_non_prose("ดู [ลิงก์](docs/a.md) และ <bad>ทำการ x</bad> <bad> ทำการ y")
        self.assertNotIn("docs/a.md", masked)
        self.assertEqual(masked.count("ทำการ"), 1)  # the closed block is masked, the stray tag is not

    def test_unwrap_prose_fences(self):
        draft = "ร่าง\n```text\nแจ้งเลื่อน deploy นะครับ\nจากวันนี้เป็นพรุ่งนี้ 10 โมง\n```\nจบ"
        out = tn.unwrap_prose_fences(draft)
        self.assertEqual(len(out), len(draft))                 # offsets kept
        self.assertEqual(out.count("\n"), draft.count("\n"))   # line numbers kept
        self.assertNotIn("```", out)
        self.assertIn("แจ้งเลื่อน deploy", tn.mask_non_prose(out))
        for code in ("```python\nprint('ครับ')\n```", "```\nconst a = 'สวัสดีครับ'\n```",
                     "```\nnpm run build && npm test\n```"):
            self.assertEqual(tn.unwrap_prose_fences(code), code, code)

    def test_json_output(self):
        code, out = run_cli(["lint", "--json", "ระบบถูกพัฒนาโดยทีมงานของเรา"])
        data = json.loads(out)
        self.assertIn("stats", data)

    def test_rule_ids_and_categories(self):
        for rule in tn.load_patterns():
            self.assertRegex(rule["id"], r"^(TR|AI|CN|RG|TM|MC|SP)\d\d$")
            self.assertIn(rule["category"], tn.CATEGORIES)

    def test_natural_messages_are_clean(self):
        for text in (
            "อัปเดตครับ แก้ API เสร็จแล้ว เหลือฝั่งแอป น่าจะเสร็จพรุ่งนี้บ่ายครับ",
            "พี่ครับ ศุกร์นี้ไม่ทันครับ API payment ยังไม่มา ถ้าตัด refund ไปรอบหน้า ศุกร์นี้ได้ครับ พี่โอเคไหมครับ",
            "ตรวจแล้วค่ะ สาเหตุคือ access token หมดอายุก่อนเวลา ผู้ใช้เลยล็อกอินไม่ได้ แก้แล้ว จะ deploy พรุ่งนี้ค่ะ",
            "ข้อมูลถูกต้องโดยรวม ราคาถูกใช้ได้นาน วันทำการถัดไปจะโอนให้ ปรากฏว่าแก้แล้ว",
        ):
            _, findings, _ = self.lint(text)
            self.assertFalse([f for f in findings if f.severity in ("error", "warn")],
                             (text, [(f.rule, f.message) for f in findings]))


class BuiltinRuleTests(IsolatedConfig):
    def lint(self, text, register="team", genre="", **cfg_over):
        cfg, _, _ = tn.load_config(cfg_over)
        findings, _ = tn.lint_text(text, cfg, register, genre)
        return {f.rule for f in findings}, findings

    def test_particle_mixed(self):
        ids, _ = self.lint("รับทราบครับ เดี๋ยวส่งให้นะคะ")
        self.assertIn("RG02", ids)
        ids, _ = self.lint("รับทราบครับ เดี๋ยวส่งให้นะคะ", particle="krap")
        self.assertNotIn("RG02", ids)  # particle set → RG01 handles it
        ids, _ = self.lint("ใช้ ครับ หรือ ค่ะ ตาม persona แล้วส่งได้เลยครับ")
        self.assertNotIn("RG02", ids)  # free-standing mentions are not the writer's voice

    def test_particle_density(self):
        ids, _ = self.lint("อัปเดตครับ แก้ API เสร็จแล้วครับ เหลือฝั่งแอปครับ น่าจะเสร็จพรุ่งนี้ครับ ขอบคุณครับ")
        self.assertIn("RG12", ids)
        ids, _ = self.lint("อัปเดตครับ แก้ API เสร็จแล้ว เหลือฝั่งแอป น่าจะเสร็จพรุ่งนี้บ่ายครับ")
        self.assertNotIn("RG12", ids)
        ids, _ = self.lint("อัปเดตครับ แก้ API เสร็จแล้วครับ เหลือฝั่งแอปครับ น่าจะเสร็จพรุ่งนี้ครับ ขอบคุณครับ",
                           register="social")
        self.assertNotIn("RG12", ids)  # LINE OA convention: a particle in every bubble

    def test_pronoun_gender(self):
        ids, _ = self.lint("ฉันแก้ให้แล้วครับ", particle="krap")
        self.assertIn("RG13", ids)
        ids, _ = self.lint("ผมแก้ให้แล้วค่ะ", particle="ka")
        self.assertIn("RG13", ids)
        ids, _ = self.lint("ทรงผมใหม่สวยมากค่ะ", particle="ka")
        self.assertNotIn("RG13", ids)

    def test_format_heavy(self):
        ids, _ = self.lint("## ภาพรวม\nแก้ bug หน้า login แล้ว รอ QA ครับ")
        self.assertIn("AI14", ids)
        ids, _ = self.lint("แก้ bug หน้า login แล้ว รอ QA ครับ")
        self.assertNotIn("AI14", ids)
        ids, _ = self.lint("เย้! ปิด sprint แล้ว! ไปกินหมูกระทะกัน!", register="casual")
        self.assertNotIn("AI14", ids)

    def test_connector_paragraph(self):
        ids, _ = self.lint("ใช้ได้แล้ว อย่างไรก็ตาม ยังมีบั๊กบน Android นอกจากนี้ ต้องเพิ่ม test")
        self.assertIn("CN01", ids)
        ids, _ = self.lint("ใช้ได้แล้ว แต่ยังมีบั๊กบน Android ต้องเพิ่ม test ด้วย")
        self.assertNotIn("CN01", ids)
        ids, _ = self.lint("| However | อย่างไรก็ตาม | แต่ |\n| Moreover | นอกจากนี้ | อีกอย่าง |")
        self.assertNotIn("CN01", ids)
        # formal: two different connectors in a paragraph are within budget
        ids, _ = self.lint("ระบบกลับมาใช้งานได้แล้ว อย่างไรก็ตาม ยังต้องติดตามผล ดังนั้น ทีมจะรายงานอีกครั้ง",
                           register="formal")
        self.assertNotIn("CN01", ids)

    def test_year_era(self):
        ids, _ = self.lint("เริ่ม 1 ต.ค. 2569 จบ 30 พ.ย. 2026")
        self.assertIn("MC09", ids)
        ids, _ = self.lint("พ.ศ. 2569 ตรงกับ ค.ศ. 2026")
        self.assertNotIn("MC09", ids)
        ids, _ = self.lint("ประชุมวันที่ 23 ต.ค. 2026", year="be")
        self.assertIn("MC09", ids)
        ids, _ = self.lint("ประชุมวันที่ 23 ต.ค. 2569", year="be")
        self.assertNotIn("MC09", ids)

    def test_spelling_map_skip(self):
        ids, _ = self.lint("ตามกฏบริษัท")
        self.assertIn("SP01", ids)
        ids, _ = self.lint("ปรากฏว่าแก้แล้ว สถานการณ์ปกติ ลดลง 30 เปอร์เซ็นต์")
        self.assertNotIn("SP01", ids)

    def test_glossary_avoid_only_flags_misspelled_transliterations(self):
        rule = [r for r in tn.load_patterns() if r["id"] == "TM01"]
        rows = [{"term": "slide", "policy": "translit", "translit": "สไลด์", "th": "", "avoid": "เลื่อน|สไลท์"},
                {"term": "cloud", "policy": "keep_en", "translit": "คลาวด์", "th": "", "avoid": "คลาว"},
                {"term": "metric", "policy": "keep_en", "translit": "เมตริก", "th": "ตัวชี้วัด",
                 "avoid": "ระบบเมตริก|เมตริกซ์"},
                {"term": "API", "policy": "keep_en", "translit": "เอพีไอ", "th": "",
                 "avoid": "เอพีไอห์ (ในแชต)|เอพีไอค์ (เมื่อหมายถึงอื่น)"}]
        cfg, _, _ = tn.load_config()

        def hits(text, register="team"):
            findings, _ = tn.lint_text(text, cfg, register, "", rules=rule, glossary=rows)
            return [f.excerpt for f in findings]

        self.assertTrue(hits("แก้สไลท์หน้า 3 แล้ว"))           # misspelled transliteration
        self.assertFalse(hits("ขอเลื่อนประชุมเป็นพรุ่งนี้"))     # wrong-sense word: not lintable
        self.assertFalse(hits("ย้ายขึ้นคลาวด์แล้ว"))             # key inside the correct form
        self.assertFalse(hits("ใช้ระบบเมตริกในรายงาน"))         # compound with another word
        self.assertTrue(hits("ดู dashboard เมตริกซ์ล่าสุด"))
        self.assertTrue(hits("เรียกเอพีไอห์ไม่ได้"))             # (ในแชต) applies in team
        self.assertFalse(hits("เรียกเอพีไอห์ไม่ได้", register="formal"))
        self.assertFalse(hits("เรียกเอพีไอค์ไม่ได้"))            # other notes cannot be checked

    def test_check_data_validates_builtin_examples(self):
        bad_rule = {"id": "XX01", "category": "register", "severity": "warn", "type": "builtin:particle_mixed",
                    "message": "m", "examples": {"bad": ["ได้ครับ"], "good": []}}
        errors = tn._check_builtin_rule(bad_rule)
        self.assertTrue(any("bad example not matched" in e for e in errors), errors)
        overlap = {"id": "XX02", "category": "spelling", "severity": "error", "type": "builtin:spelling_map",
                   "message": "m", "map": {"กฏ": "กฎ", "ปรากฎ": "ปรากฏ"}}
        self.assertTrue(tn._check_builtin_rule(overlap))
        overlap["skip"] = ["ปรากฏ"]
        self.assertFalse(tn._check_builtin_rule(overlap))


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

    SLIDE_TEXT = ("สรุปผล sprint สำหรับทำ slide ครับ ปิด story ได้ 18 จาก 21 ครับ "
                  "crash rate ลดลงเหลือ 0.4% ส่วน API ของ partner ยังไม่นิ่งครับ")

    def test_hook_genre_from_path_not_content(self):
        payload = {"tool_name": "Write", "tool_input": {"file_path": "notes.md", "content": self.SLIDE_TEXT}}
        code, out = run_cli(["hook", "post"], stdin_text=json.dumps(payload, ensure_ascii=False))
        self.assertNotIn("RG06", out)  # content mentions "slide" but the file is not a deck

    def test_hook_genre_slides_by_path(self):
        payload = {"tool_name": "Write",
                   "tool_input": {"file_path": "deck/sprint-24-slides.md", "content": self.SLIDE_TEXT}}
        code, out = run_cli(["hook", "post"], stdin_text=json.dumps(payload, ensure_ascii=False))
        self.assertIn("RG06", json.loads(out)["hookSpecificOutput"]["additionalContext"])

    def test_hook_bad_arguments_never_exit_2(self):
        # exit 2 from argparse would block the tool call in a PreToolUse hook
        code, out = run_cli(["hook", "pre", "--unknown"], stdin_text=json.dumps(self.PAYLOAD))
        self.assertEqual((code, out.strip()), (0, ""))

    def test_hook_reads_utf8_stdin_on_non_utf8_locale(self):
        # Windows pipes default to the ANSI code page; Claude Code sends UTF-8 JSON
        import subprocess
        script = ROOT / "skills" / "thai-writing" / "scripts" / "thai_native.py"
        env = dict(os.environ, PYTHONIOENCODING="cp1252", PYTHONUTF8="0", THAI_NATIVE_HOME=self.tmp.name)
        proc = subprocess.run([sys.executable, str(script), "hook", "post"],
                              input=json.dumps(self.PAYLOAD, ensure_ascii=False).encode("utf-8"),
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, cwd=self.tmp.name)
        self.assertEqual(proc.returncode, 0)
        data = json.loads(proc.stdout.decode("utf-8"))
        self.assertIn("ทำการ", data["hookSpecificOutput"]["additionalContext"])

    def test_pre_hook_block_once_state_in_plugin_data(self):
        run_cli(["config", "set", "post_hook", "block-once"])
        payload = {"tool_name": "mcp__jira__add_comment",
                   "tool_input": {"body": self.PAYLOAD["tool_input"]["content"] + " อย่างไรก็ตาม นอกจากนี้ ยังมีการปรับปรุง"}}
        env = {"CLAUDE_PLUGIN_DATA": self.tmp.name}
        _, first = run_cli(["hook", "pre"], stdin_text=json.dumps(payload), env=env)
        _, second = run_cli(["hook", "pre"], stdin_text=json.dumps(payload), env=env)
        self.assertEqual(json.loads(first)["hookSpecificOutput"]["permissionDecision"], "deny")
        self.assertNotIn("permissionDecision", json.loads(second)["hookSpecificOutput"])
        self.assertTrue((Path(self.tmp.name) / "thai-native-hook-seen.txt").is_file())

    def test_hook_genre_helper(self):
        self.assertEqual(tn._hook_genre({"file_path": "docs/สไลด์-q3.md"}), "slides")
        self.assertEqual(tn._hook_genre({"path": "talks/deck.md"}), "slides")
        self.assertEqual(tn._hook_genre({"file_path": "README.md", "content": "slide deck สไลด์"}), "")
        self.assertEqual(tn._hook_genre({}), "")


class PromptHookTests(IsolatedConfig):
    def run_prompt(self, prompt, env=None):
        env = dict({"THAI_NATIVE_SETUP_PROMPT": "off"}, **(env or {}))   # SetupPromptTests cover the question
        return run_cli(["hook", "prompt"], stdin_text=json.dumps({"prompt": prompt}), env=env)

    def test_thai_prompt_with_terms(self):
        code, out = self.run_prompt("ช่วยเขียน comment ว่า deploy ขึ้น staging แล้ว ต้อง rollback database ก่อน")
        self.assertEqual(code, 0)
        data = json.loads(out)
        ctx = data["hookSpecificOutput"]["additionalContext"]
        self.assertEqual(data["hookSpecificOutput"]["hookEventName"], "UserPromptSubmit")
        self.assertIn("deploy", ctx)
        self.assertIn("ฐานข้อมูล", ctx)

    def test_prompt_note_has_no_formal_renderings(self):
        # 0.2.0 bench: formal renderings pushed here leaked into team and business documents
        note = tn.prompt_term_note("เขียน PR description ภาษาไทย refactor navigation มี breaking change e2e ผ่าน",
                                   {"register": "auto"})
        self.assertIn("keep English", note)
        self.assertIn("refactor", note)
        for leaked in ("ปรับโครงสร้างโค้ด", "การทดสอบตั้งแต่ต้นจนจบ", "first mention"):
            self.assertNotIn(leaked, note)

    def test_prompt_note_skips_polysemous_words(self):
        note = tn.prompt_term_note("pagination ใช้ cursor หรือ page และ copy หน้า onboarding", {"register": "auto"})
        self.assertNotIn("page→", note)
        self.assertNotIn("copy→", note)
        self.assertIn("pagination", note)
        # long bench 0.2.2: "client timeout" → "ฝั่งลูกค้า", "git tag" → แท็ก/tag mixed
        note = tn.prompt_term_note("timeout ฝั่ง client แล้ว rebuild จาก git tag v4.11.3 ใหม่", {"register": "auto"})
        self.assertNotIn("client→", note)
        self.assertNotIn("tag→", note)

    def test_prompt_note_reader_line_only_for_tech_terms(self):
        tech = tn.prompt_term_note("แจ้งทีมว่า deploy ขึ้น staging แล้ว", {"register": "auto"})
        self.assertIn("readers outside tech", tech)
        office = tn.prompt_term_note("เขียนอีเมลทวงเงินลูกค้า invoice ยอด 53,500 บาท รวม VAT", {"register": "auto"})
        self.assertIn("VAT", office)
        self.assertNotIn("readers outside tech", office)

    def test_prompt_note_long_text_line(self):
        short = tn.prompt_term_note("ช่วยแปลหน่อย deploy แล้ว rollback", {"register": "auto"})
        self.assertNotIn("long text", short)
        long_prompt = "ช่วยแปล design doc นี้ " + "The sync queue retries with backoff before rollout. " * 40
        self.assertIn("long text: write each term one way", tn.prompt_term_note(long_prompt, {"register": "auto"}))

    def test_english_prompt_is_silent_in_auto(self):
        code, out = self.run_prompt("please deploy the hotfix to staging")
        self.assertEqual((code, out.strip()), (0, ""))

    def test_english_prompt_mentioning_thai(self):
        code, out = self.run_prompt("Translate to Thai: deploy the hotfix to staging")
        self.assertIn("deploy", out)

    def test_always_mode(self):
        run_cli(["config", "set", "prompt_hook", "always"])
        code, out = self.run_prompt("please deploy the hotfix to staging")
        self.assertIn("staging", out)

    def test_off_mode(self):
        run_cli(["config", "set", "prompt_hook", "off"])
        code, out = self.run_prompt("ช่วย deploy ขึ้น staging")
        self.assertEqual(out.strip(), "")

    def test_no_terms_is_silent(self):
        code, out = self.run_prompt("สวัสดีครับ วันนี้อากาศดีมาก")
        self.assertEqual(out.strip(), "")

    def test_alias_event_name(self):
        code, out = run_cli(["hook", "user-prompt-submit"], stdin_text=json.dumps({"prompt": "ช่วย deploy ขึ้น staging"}))
        self.assertIn("staging", out)


if __name__ == "__main__":
    unittest.main()


class SetupPromptTests(IsolatedConfig):
    """First use: until particle/register/term_policy/file_hook are set, the prompt hook asks Claude to ask."""

    def ctx(self, prompt, session="s1", argv=()):
        data_dir = os.path.join(self.tmp.name, "data")
        code, out = run_cli(["hook", "prompt"] + list(argv), env={"CLAUDE_PLUGIN_DATA": data_dir},
                            stdin_text=json.dumps({"prompt": prompt, "session_id": session}))
        self.assertEqual(code, 0)
        return json.loads(out)["hookSpecificOutput"]["additionalContext"] if out.strip() else ""

    def test_asks_once_per_session_when_unset(self):
        first = self.ctx("ช่วยเขียนไลน์ถึงแม่หน่อย")
        self.assertIn("not set up", first)
        self.assertIn("config set particle=", first)
        self.assertEqual(self.ctx("ช่วยเขียนไลน์ถึงแม่หน่อย"), "")            # same session: asked already
        self.assertIn("not set up", self.ctx("เขียนอีเมลหน่อย", session="s2"))  # new session asks again

    def test_english_prompt_is_not_asked(self):
        self.assertEqual(self.ctx("Write a Python function"), "")

    def test_saved_settings_stop_the_question(self):
        code, _ = run_cli(["config", "set", "particle=krap", "register=auto", "term_policy=auto", "file_hook=warn"])
        self.assertEqual(code, 0)
        self.assertNotIn("not set up", self.ctx("ช่วยเขียนไลน์ถึงแม่หน่อย", session="s3"))

    def test_user_config_values_count_and_placeholders_do_not(self):
        opts = ["--plugin-option", "particle=ka", "--plugin-option", "register=${user_config.register}"]
        ctx = self.ctx("ช่วยเขียนไลน์ถึงแม่หน่อย", session="s4", argv=opts)
        self.assertIn("not set: register, term_policy, file_hook", ctx)

    def test_plugin_option_env_counts_and_placeholders_do_not(self):
        # hooks get userConfig as CLAUDE_PLUGIN_OPTION_<KEY>; shell-form hooks may not use ${user_config.*}
        data_dir = os.path.join(self.tmp.name, "data")
        env = {"CLAUDE_PLUGIN_DATA": data_dir, "CLAUDE_PLUGIN_OPTION_PARTICLE": "ka",
               "CLAUDE_PLUGIN_OPTION_TERM_POLICY": "${user_config.term_policy}"}
        code, out = run_cli(["hook", "prompt"], env=env,
                            stdin_text=json.dumps({"prompt": "ช่วยเขียนไลน์ถึงแม่หน่อย", "session_id": "s6"}))
        self.assertEqual(code, 0)
        self.assertIn("not set: register, term_policy, file_hook", out)

    def test_unattended_runs_are_not_asked(self):
        data_dir = os.path.join(self.tmp.name, "data")
        payload = {"prompt": "ช่วยเขียนไลน์ถึงแม่หน่อย", "session_id": "s7", "permission_mode": "dontAsk"}
        code, out = run_cli(["hook", "prompt"], env={"CLAUDE_PLUGIN_DATA": data_dir}, stdin_text=json.dumps(payload))
        self.assertNotIn("not set up", out)
        payload = {"prompt": "ช่วยเขียนไลน์ถึงแม่หน่อย", "session_id": "s8"}
        code, out = run_cli(["hook", "prompt"], env={"CLAUDE_PLUGIN_DATA": data_dir, "CLAUDE_CODE_EVAL_CONFINED": "1"},
                            stdin_text=json.dumps(payload))
        self.assertNotIn("not set up", out)

    def test_hooks_do_not_use_user_config_placeholders(self):
        hooks = (ROOT / "hooks" / "hooks.json").read_text(encoding="utf-8")
        self.assertNotIn("${user_config.", hooks)

    def test_can_be_turned_off(self):
        run_cli(["config", "set", "setup_prompt", "off"])
        self.assertEqual(self.ctx("ช่วยเขียนไลน์ถึงแม่หน่อย", session="s5"), "")

    def test_config_set_rejects_bad_pairs(self):
        code, _ = run_cli(["config", "set", "particle=maybe"])
        self.assertEqual(code, 2)
