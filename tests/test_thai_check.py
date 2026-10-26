"""Tests for skills/thai-writing/scripts/thai_check.py (check-source, compare) and the lint rules
added with it (MC10, AI15, AI16, TR19).

Run: python3 -m unittest discover -s tests -v
"""
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "thai-writing" / "scripts"
sys.path.insert(0, str(SCRIPTS))

import thai_native as tn  # noqa: E402
import thai_check as tc  # noqa: E402

# a small glossary so term tests do not depend on assets/glossary.csv
ROWS = [
    {"term": "deploy", "aliases": "deployed|deploying", "policy": "keep_en", "th": "นำขึ้นระบบ",
     "translit": "ดีพลอย", "th_official": "", "formal_policy": "th_en", "casual_policy": "",
     "avoid": "การปรับใช้|ทำการ deploy"},
    {"term": "database", "aliases": "DB", "policy": "translate", "th": "ฐานข้อมูล", "translit": "ดาตาเบส",
     "th_official": "", "formal_policy": "", "casual_policy": "keep_en", "avoid": ""},
    {"term": "app", "aliases": "apps", "policy": "translit", "th": "", "translit": "แอป", "th_official": "",
     "formal_policy": "", "casual_policy": "", "avoid": "แอพ"},
    {"term": "test", "aliases": "tests|testing", "policy": "keep_en", "th": "ทดสอบ", "translit": "เทสต์",
     "th_official": "", "formal_policy": "translate", "casual_policy": "", "avoid": ""},
    {"term": "test case", "aliases": "test cases", "policy": "keep_en", "th": "", "translit": "เทสต์เคส",
     "th_official": "", "formal_policy": "", "casual_policy": "", "avoid": ""},
]


def run_cli(argv, stdin_text=None, env=None):
    old_env = dict(os.environ)
    old_stdin = sys.stdin
    if env:
        os.environ.update(env)
    if stdin_text is not None:
        sys.stdin = io.StringIO(stdin_text)
    buf = io.StringIO()
    try:
        with redirect_stdout(buf), redirect_stderr(io.StringIO()):
            code = tn.main(argv)
    finally:
        sys.stdin = old_stdin
        os.environ.clear()
        os.environ.update(old_env)
    return code, buf.getvalue()


class Isolated(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.old_env = dict(os.environ)
        os.environ["THAI_NATIVE_HOME"] = self.tmp.name
        os.environ["CLAUDE_PLUGIN_DATA"] = self.tmp.name
        for k in list(os.environ):
            if k.startswith("CLAUDE_PLUGIN_OPTION_") or (k.startswith("THAI_NATIVE_") and k != "THAI_NATIVE_HOME"):
                del os.environ[k]
        self.old_cwd = os.getcwd()
        os.chdir(self.tmp.name)
        tn._PLUGIN_OPTIONS = {}
        self.cfg, _, _ = tn.load_config()

    def tearDown(self):
        os.chdir(self.old_cwd)
        os.environ.clear()
        os.environ.update(self.old_env)
        self.tmp.cleanup()

    def check(self, source, target, register="team", rows=None, **kw):
        issues, stats = tc.check_source(source, target, self.cfg, register, rows if rows is not None else ROWS, **kw)
        return issues, stats

    def rules(self, source, target, **kw):
        return [(i.rule, i.severity) for i in self.check(source, target, **kw)[0]]

    def write(self, name, text):
        path = Path(self.tmp.name) / name
        path.write_text(text, encoding="utf-8")
        return str(path)


class NumberTests(Isolated):
    def test_equivalent_forms_match(self):
        src = ("The build takes 1,000 seconds. Release on Oct 23, 2026 at 2 PM. "
               "Checkout is up to 2x faster and 30% cheaper.")
        tgt = ("build ใช้เวลา 1000 วินาที ออกวันที่ 23 ต.ค. 2569 เวลา 14.00 น. "
               "ชำระเงินเร็วขึ้นสูงสุด 2 เท่า และถูกลงร้อยละ 30")
        self.assertNotIn("AC01", [r for r, _ in self.rules(src, tgt)])

    def test_changed_number_is_flagged(self):
        issues, _ = self.check("The build takes about 30 minutes.", "build ใช้เวลาประมาณ 20 นาที")
        missing = [i for i in issues if i.rule == "AC01" and i.severity == "warn"]
        extra = [i for i in issues if i.rule == "AC01" and i.severity == "info"]
        self.assertEqual(len(missing), 1)
        self.assertIn("30", missing[0].message)
        self.assertIn("20", extra[0].message)

    def test_near_misses_are_not_numbers(self):
        # list markers, e2e, number words and backticked numbers
        cases = [
            ("1. Clone the repo\n2. Run the tests", "- clone repo\n- รัน test"),
            ("Run the end-to-end suite and ask at least one reviewer.", "รัน e2e แล้วขอ reviewer อย่างน้อย 1 คน"),
            ("Deploy at 2 PM.", "deploy ตอนบ่ายสอง"),
            ("The server responds with 429.", "server จะตอบ `429`"),
        ]
        for src, tgt in cases:
            self.assertNotIn("AC01", [r for r, _ in self.rules(src, tgt)], (src, tgt))

    def test_word_guard_does_not_excuse_digits(self):
        # ห้าม contains ห้า (5) and สามารถ contains สาม (3): neither may excuse a dropped number
        rules = self.rules("Retry 5 times. You can wait 3 minutes.", "ห้าม retry ซ้ำ สามารถรอได้")
        self.assertEqual(rules.count(("AC01", "warn")), 2)


class ProtectedTokenTests(Isolated):
    SRC = ("Set $API_KEY, then greet {name} with %s and {{count}} items. "
           "See https://example.com/docs or mail dev@example.com. Ping @fern about MOB-412.")

    def test_kept_tokens_pass(self):
        tgt = ("ตั้งค่า $API_KEY แล้วทัก {name} ด้วย %s และ {{count}} รายการ "
               "ดูที่ https://example.com/docs หรืออีเมล dev@example.com ทัก @fern เรื่อง MOB-412")
        self.assertFalse([r for r in self.rules(self.SRC, tgt) if r[0] == "AC02"])

    def test_changed_tokens_fail(self):
        tgt = ("ตั้งค่า API key แล้วทัก {ชื่อ} ด้วย %s และ {{count}} รายการ "
               "ดูที่ https://example.com/doc หรืออีเมล dev@example.com ทัก fern เรื่อง ticket")
        issues, _ = self.check(self.SRC, tgt)
        msgs = " ".join(i.message for i in issues if i.rule == "AC02")
        for token in ("$API_KEY", "{name}", "https://example.com/docs", "@fern", "MOB-412"):
            self.assertIn(token, msgs)
        self.assertTrue(any(i.severity == "error" for i in issues if "placeholder" in i.message))
        self.assertTrue(any(i.severity == "warn" for i in issues if "ที่ต้นฉบับไม่มี" in i.message))

    def test_tokens_touching_thai_text(self):
        src = "Ping @fern about MOB-412, mail dev@example.com and set $API_KEY first."
        tgt = "ทัก@fernเรื่องMOB-412 ส่งอีเมลไปที่dev@example.com และตั้ง $API_KEYก่อน"
        self.assertFalse([r for r in self.rules(src, tgt) if r[0] == "AC02"])

    def test_code_blocks(self):
        src = "Run:\n\n```bash\n# install\nnpm ci\n```\n"
        self.assertFalse(self.rules(src, "รัน:\n\n```bash\n# install\nnpm ci\n```\n"))
        self.assertIn(("AC02", "info"), self.rules(src, "รัน:\n\n```bash\n# ติดตั้ง\nnpm ci\n```\n"))
        self.assertIn(("AC02", "error"), self.rules(src, "รัน:\n\n```bash\n# install\nnpm install\n```\n"))

    def test_inline_code(self):
        src = "Run `npm ci` before `make test`."
        self.assertIn(("AC02", "info"), self.rules(src, "รัน npm ci ก่อน `make test`"))   # backticks dropped
        self.assertIn(("AC02", "warn"), self.rules(src, "รันคำสั่งติดตั้งก่อน `make test`"))  # gone

    def test_ticket_like_standards_are_not_tickets(self):
        self.assertFalse(self.rules("Files are UTF-8 and hashes use SHA-256.",
                                    "ไฟล์เป็นยูทีเอฟแปด และ hash ใช้ชาสองห้าหก"))


class ModalityTests(Isolated):
    def test_dropped_hedge(self):
        src = "Fixed an issue where notifications might not appear on some Android devices."
        self.assertIn(("AC04", "warn"), self.rules(src, "แก้ปัญหาการแจ้งเตือนไม่แสดงบน Android บางรุ่น"))
        self.assertNotIn("AC04", [r for r, _ in self.rules(src, "แก้ปัญหาการแจ้งเตือนอาจไม่แสดงบน Android บางรุ่น")])

    def test_negation(self):
        src = "Never merge with failing checks."
        self.assertIn(("AC04", "warn"), self.rules(src, "merge ได้แม้ check ยังแดง"))
        for tgt in ("ห้าม merge ตอนที่ check ยังไม่ผ่าน", "อย่า merge ตอน check แดง"):
            self.assertNotIn("AC04", [r for r, _ in self.rules(src, tgt)], tgt)

    def test_obligation_and_recommendation(self):
        self.assertIn(("AC04", "warn"), self.rules("Every request must include a token.", "ทุก request ควรแนบ token"))
        self.assertFalse(self.rules("Every request must include a token.", "ทุก request ต้องแนบ token"))
        # imperative ให้ carries the instruction in Thai docs
        self.assertFalse(self.rules("You must run the tests before you push.", "ก่อน push ให้รัน test ให้ผ่าน"))
        self.assertFalse(self.rules("It is recommended that you use the script.", "แนะนำให้ใช้สคริปต์"))
        # ...but not when the translation downgrades must to ควร
        self.assertIn(("AC04", "warn"), self.rules("You must run the tests before you push.",
                                                   "ก่อน push ควรรัน test ให้ผ่าน"))

    def test_near_misses(self):
        # May as a month, "can" kept by ได้, will without จะ is only info
        self.assertFalse(self.rules("The sprint ends on May 5.", "sprint จบวันที่ 5 พ.ค."))
        self.assertFalse(self.rules("You can now pay in the app.", "จ่ายในแอปได้แล้ว"))
        self.assertEqual(self.rules("We will release on Friday.", "release วันศุกร์"), [("AC04", "info")])

    def test_requests_idioms_and_negative_questions(self):
        for src, tgt in (("We need the copy by Wednesday so QA can test it.", "ขอ copy ภายในวันพุธนะคะ QA จะได้เทสต์"),
                         ("I sent you the link. Can you check it?", "ส่งลิงก์ให้แล้วนะครับ ลองเปิดดูหน่อย"),
                         ("Don't hesitate to reach out.", "ทักมาได้เลย"),
                         ("Should you need anything, let me know.", "หากต้องการอะไร บอกได้เลย"),
                         ("Isn't it deployed yet? — Yes, it is.", "deploy แล้วครับ")):
            self.assertNotIn("AC04", [r for r, _ in self.rules(src, tgt)], src)
        self.assertIn(("AC04", "warn"), self.rules("Don't push to main.", "push เข้า main ได้"))

    def test_paragraph_alignment_finds_the_paragraph(self):
        src = ("Clone the repository and create a branch from main before you start working.\n\n"
               "Do not push directly to main under any circumstances, please.\n\n"
               "Open a pull request and wait for a reviewer to approve your change.")
        tgt = ("clone repository แล้วแตก branch จาก main ก่อนเริ่มงาน\n\n"
               "push ตรงเข้า main ได้ทุกกรณี\n\n"
               "เปิด pull request แล้วรอ reviewer approve ก่อนนะ ยังไม่ต้องรีบ")
        issues, stats = self.check(src, tgt)
        self.assertEqual(stats["aligned"], "paragraph")
        neg = [i for i in issues if i.rule == "AC04" and i.key[1] == "neg"]
        self.assertEqual(len(neg), 1)
        self.assertIn("¶2", neg[0].message)
        self.assertEqual(neg[0].line, 3)
        # the same drop is invisible to a whole-document check: ¶3 has ไม่
        issues, _ = self.check(src, tgt, doc_level=True)
        self.assertFalse([i for i in issues if i.rule == "AC04" and i.key[1] == "neg"])


class StructureAndNotesTests(Isolated):
    def test_bullets_and_links(self):
        src = "- one [docs](https://a.example/docs)\n- two\n- three"
        self.assertIn(("AC03", "warn"), self.rules(src, "- หนึ่ง [เอกสาร](https://a.example/docs)\n- สอง"))
        self.assertIn(("AC03", "warn"), self.rules(src, "- หนึ่ง เอกสาร https://a.example/docs\n- สอง\n- สาม"))
        # prose turned into a list is only info
        self.assertEqual(self.rules("Clone it. Then build it.", "- clone\n- แล้ว build"), [("AC03", "info")])

    def test_translator_notes_are_skipped(self):
        src = "Version 4.2 fixes a crash."
        tgt = "เวอร์ชัน 4.2 แก้ปัญหาแอปค้าง\n\n---\n\nหมายเหตุ: ผมแปล crash ว่าแอปค้าง ตามเวอร์ชัน 3 ที่ทีมใช้"
        issues, stats = self.check(src, tgt)
        self.assertEqual(stats["notes_skipped"], 2)
        self.assertEqual([i.rule for i in issues], ["AC00"])  # the 3 in the note is not an extra number
        self.assertIn("AC01", [i.rule for i in self.check(src, tgt, keep_notes=True)[0]])

    def test_first_person_source_keeps_first_person_translation(self):
        src = "I fixed the login bug.\n\nI will write a test for it."
        tgt = "ผมแก้บั๊ก login แล้ว\n\nผมจะเขียน test เพิ่ม"
        self.assertEqual(self.check(src, tgt)[1]["notes_skipped"], 0)

    def test_length_ratio(self):
        src = " ".join(["The payment service was down for forty minutes after a faulty deployment."] * 4)
        self.assertIn(("AC05", "info"), self.rules(src, "ระบบล่ม"))
        self.assertNotIn("AC05", [r for r, _ in self.rules(src, "ระบบชำระเงินล่ม 40 นาทีหลัง deploy เวอร์ชันที่มีปัญหา " * 4)])


class TermTests(Isolated):
    def test_consistency_english_vs_translit(self):
        issues, _ = self.check("Deploy to staging, then deploy again.", "deploy ขึ้น staging แล้วดีพลอยอีกรอบ")
        tm06 = [i for i in issues if i.rule == "TM06"]
        self.assertEqual(len(tm06), 1)
        self.assertEqual(tm06[0].severity, "warn")

    def test_consistency_near_misses(self):
        # a Thai (English) gloss is one rendering; a longer term claims its own span; App Store is a name
        self.assertFalse(self.rules("Deploy now. Deploy again later.", "นำขึ้นระบบ (deploy) ตอนนี้ แล้วนำขึ้นระบบอีกรอบทีหลัง",
                                    register="formal"))
        self.assertFalse(self.rules("Run the test and the test case.", "รัน test แล้วเปิดเทสต์เคส"))
        self.assertFalse(self.rules("Get the app from the App Store.", "โหลดแอปจาก App Store"))

    def test_avoid_form(self):
        issues, _ = self.check("We deploy tonight.", "คืนนี้จะมีการปรับใช้ระบบ")
        self.assertIn(("TM05", "warn"), [(i.rule, i.severity) for i in issues])

    def test_policy_for_non_technical_readers(self):
        # formal: database → ฐานข้อมูล; keeping the English word is reported (info), the Thai word is fine
        self.assertIn(("TM05", "info"), self.rules("We updated the database.", "อัปเดต database แล้ว", register="formal"))
        self.assertFalse(self.rules("We updated the database.", "อัปเดตฐานข้อมูลแล้ว", register="formal"))
        # keep_en term written in Thai is a style choice, not reported
        self.assertFalse(self.rules("Use the sandbox for testing.", "ตอนทดสอบให้ใช้ sandbox"))


class DateSwapTests(Isolated):
    """0.2.0 review: day and month swapped must not match crosswise."""
    def test_check_source_flags_swapped_date(self):
        self.assertIn(("AC01", "warn"), self.rules("The release is on March 5.", "ปล่อยวันที่ 3 พ.ค."))
        self.assertNotIn("AC01", [r for r, _ in self.rules("The release is on March 5.", "ปล่อยวันที่ 5 มี.ค.")])

    def test_compare_reverts_swapped_date(self):
        r = tc.compare_texts("วันที่ 5 มี.ค. ปล่อยแอป", "วันที่ 3 พ.ค. ปล่อยแอป", self.cfg, "team", glossary=ROWS)
        self.assertEqual([p["verdict"] for p in r["paragraphs"]], ["revert"])


class CompareTests(Isolated):
    DRAFT = ("ระบบถูกพัฒนาโดยทีมงานของเรา และเราจะทำการ deploy ขึ้น production คืนนี้\n\n"
             "ทีม QA ทดสอบบน Android 14 ครบแล้ว ผลผ่านทุกเคส\n\n"
             "build ใช้เวลาประมาณ 30 นาที ห้ามกด merge ระหว่างนั้น\n\n"
             "ถ้าเจอปัญหา ทักมาในห้อง #release ได้เลย\n\n"
             "ห้าม push ตรงเข้า main ถ้า test ยังไม่ผ่าน")
    REVISED = ("ทีมพัฒนาระบบนี้เอง คืนนี้จะ deploy ขึ้น production\n\n"
               "ฝ่ายประกันคุณภาพได้ดำเนินการตรวจสอบแอปพลิเคชันบน Android 14 อย่างครบถ้วน\n\n"
               "build ใช้เวลาประมาณ 20 นาที ห้ามกด merge ระหว่างนั้น\n\n"
               "ถ้าเจอปัญหา ทักมาในห้อง #release ได้เลย\n\n"
               "push ตรงเข้า main ได้ถ้า test ผ่านแล้ว")

    def verdicts(self, draft, revised, **kw):
        r = tc.compare_texts(draft, revised, self.cfg, "team", glossary=ROWS, **kw)
        return [p["verdict"] for p in r["paragraphs"]], r

    def test_verdicts(self):
        v, r = self.verdicts(self.DRAFT, self.REVISED)
        self.assertEqual(v, ["keep", "revert", "revert", "same", "review"])
        self.assertEqual(r["summary"]["revert"], [2, 3])
        reasons = {p["n"]: " ".join(p["reasons"]) for p in r["paragraphs"]}
        self.assertIn("35%", reasons[2])          # unflagged paragraph rewritten
        self.assertIn("30", reasons[3])           # number changed
        self.assertIn("คำปฏิเสธ", reasons[5])     # ห้าม … ไม่ → ได้
        out = tc.format_compare(r)
        self.assertIn("REVERT ¶2, ¶3", out)
        self.assertIn("REVIEW ¶5", out)

    def test_merge_restores_reverted_paragraphs(self):
        _, r = self.verdicts(self.DRAFT, self.REVISED)
        merged = tc.merge_reverted(self.REVISED, r)
        blocks = [b.text for b in tc.split_blocks(merged)]
        self.assertTrue(blocks[0].startswith("ทีมพัฒนาระบบนี้เอง"))      # keep: revision
        self.assertTrue(blocks[1].startswith("ทีม QA ทดสอบ"))            # revert: draft
        self.assertIn("30 นาที", blocks[2])
        self.assertTrue(blocks[4].startswith("push ตรงเข้า main ได้"))   # review: left to Claude

    def test_identical_and_light_edits_are_accepted(self):
        v, r = self.verdicts(self.DRAFT, self.DRAFT)
        self.assertEqual(set(v), {"same"})
        self.assertIn("ACCEPT", tc.format_compare(r))
        light = self.DRAFT.replace("ผลผ่านทุกเคส", "ผ่านทุกเคส")
        v, _ = self.verdicts(self.DRAFT, light)
        self.assertEqual(v[1], "keep")

    def test_inserted_and_deleted_paragraphs(self):
        draft = "ย่อหน้าแรกพูดเรื่อง deploy คืนนี้\n\nย่อหน้าสองพูดเรื่อง rollback ถ้ามีปัญหา\n\nย่อหน้าสามขอบคุณทีม QA"
        revised = "ย่อหน้าแรกพูดเรื่อง deploy คืนนี้\n\nย่อหน้าสามขอบคุณทีม QA\n\nย่อหน้าใหม่ที่เพิ่มเข้ามาเองทั้งหมด"
        v, _ = self.verdicts(draft, revised)
        self.assertEqual(v.count("same"), 2)
        self.assertEqual(v.count("review"), 2)

    def test_source_findings_before_after(self):
        src = "Deploy at 10 PM.\n\nYou must not push to main."
        draft = "deploy ตอน 22.00 น.\n\nห้าม push เข้า main"
        revised = "deploy ตอน 22.00 น.\n\npush เข้า main ได้ตามสะดวก"
        v, r = self.verdicts(draft, revised, source=src)
        self.assertEqual(v, ["same", "revert"])
        self.assertEqual(r["summary"]["source_issues"][0], 0)
        self.assertGreater(r["summary"]["source_issues"][1], 0)

    def test_snapshot_cli_flow(self):
        path = self.write("note.md", self.DRAFT)
        code, out = run_cli(["compare", "--snapshot", path])
        self.assertEqual(code, 0)
        Path(path).write_text(self.REVISED, encoding="utf-8")
        merged = str(Path(self.tmp.name) / "merged.md")
        code, out = run_cli(["compare", "--revised", path, "--merged", merged])
        self.assertEqual(code, 0)
        self.assertIn("REVERT ¶2, ¶3", out)
        self.assertIn("30 นาที", Path(merged).read_text(encoding="utf-8"))
        code, out = run_cli(["compare", "--revised", path, "--json"])
        self.assertEqual(json.loads(out)["summary"]["revert"], [2, 3])
        code, _ = run_cli(["compare", "--revised", self.write("other.md", "ข้อความ")])
        self.assertEqual(code, 2)  # no snapshot and no --draft


class CliTests(Isolated):
    def test_check_source_cli(self):
        src = self.write("en.md", "Every request must include a token. Limit: 100 per minute.")
        good = self.write("th.md", "ทุก request ต้องแนบ token จำกัด 100 ครั้งต่อนาที")
        bad = self.write("th-bad.md", "ทุก request ควรแนบ token")
        code, out = run_cli(["check-source", "--source", src, "--target", good])
        self.assertEqual(code, 0)
        self.assertIn("ไม่พบปัญหา", out)
        code, out = run_cli(["check-source", "--source", src, "--target", bad, "--strict"])
        self.assertEqual(code, 1)
        self.assertIn("AC01", out)
        self.assertIn("AC04", out)
        code, out = run_cli(["check-source", "--source-text", "Never merge.", "--json"], stdin_text="merge ได้เลย")
        data = json.loads(out)
        self.assertEqual(data["findings"][0]["rule"], "AC04")
        code, _ = run_cli(["check-source", "--target", good])
        self.assertEqual(code, 2)

    def test_runs_as_script(self):
        # the script is __main__; thai_check must reuse it rather than import a second copy
        env = dict(os.environ, THAI_NATIVE_HOME=self.tmp.name)
        proc = subprocess.run([sys.executable, str(SCRIPTS / "thai_native.py"), "check-source",
                               "--source-text", "Never merge with failing checks.",
                               "--target-text", "merge ได้แม้ check ยังแดง"],
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, cwd=self.tmp.name)
        self.assertEqual(proc.returncode, 0, proc.stderr.decode("utf-8"))
        self.assertIn("AC04", proc.stdout.decode("utf-8"))


class NewLintRuleTests(Isolated):
    def lint(self, text, register="team"):
        findings, _ = tn.lint_text(text, self.cfg, register, "")
        return {(f.rule, f.severity) for f in findings}

    def test_rules_have_examples_checked_by_check_data(self):
        rules = {r["id"]: r for r in tn.load_patterns()}
        for rid in ("MC10", "AI15", "AI16", "TR19"):
            ex = rules[rid]["examples"]
            self.assertGreaterEqual(len(ex["bad"]), 2, rid)
            self.assertGreaterEqual(len(ex["good"]), 2, rid)
        code, out = run_cli(["check-data"])
        self.assertEqual(code, 0, out)

    def test_foreign_script(self):
        self.assertIn(("MC10", "error"), self.lint("ระบบจะ自动ส่งอีเมลให้ลูกค้า"))
        self.assertIn(("MC10", "error"), self.lint("แก้บั๊กใน модульนี้แล้ว"))
        self.assertNotIn(("MC10", "error"), self.lint("ร้านราเมน 一蘭 (อิจิรัน) เปิดสาขาใหม่ เวลาตอบกลับ 20 μs"))

    def test_chatbot_meta(self):
        self.assertIn(("AI15", "warn"), self.lint("ร่างไว้แล้ว\n\nถ้าอยากให้เป็นทางการขึ้น บอกได้เลยครับ"))
        self.assertIn(("AI16", "warn"), self.lint("ผมไม่มีเครื่องมือเชื่อมต่อ Jira เลยโพสต์ให้ไม่ได้"))
        self.assertIn(("AI16", "warn"), self.lint("คัดลอกข้อความนี้ไปวางใน ticket ได้เลย"))
        # a deliverable that offers details or reports a real posting problem is fine
        for text in ("หากต้องการรายละเอียดเพิ่มเติม แจ้งได้เลยครับ", "ผมลองแล้ว โพสต์ไม่ได้ครับ สิทธิ์ไม่พอ",
                     "ผมยังไม่ได้ส่งอีเมลให้ เพราะรอพี่ approve ก่อน", "คัดลอกคำสั่งนี้ไปวางใน terminal ได้เลย"):
            ids = {r for r, _ in self.lint(text)}
            self.assertFalse(ids & {"AI15", "AI16"}, text)

    def test_lead_line_that_explains_choices(self):
        for text in ("ร่างนี้ใช้ ครับ ตาม config ถ้าจะใช้ ค่ะ บอกได้เลย\n\nพี่ต้นครับ ฝาก review PR หน่อยครับ",
                     "ผมไม่ได้ใช้ตามรายการศัพท์ทีมเทคที่ระบบแนบมา\n\nการสอนแบบเพื่อนช่วยเพื่อนได้รับการศึกษาอย่างกว้างขวาง"):
            self.assertIn(("AI21", "warn"), self.lint(text), text)
        for text in ("1 พ.ย. 2569 ตรงกับวันอาทิตย์ ช่วยเช็กวันอีกครั้งก่อนส่ง", "แนบเอกสารที่ระบบส่งมาในอีเมลยืนยันด้วยนะคะ"):
            self.assertNotIn("AI21", {r for r, _ in self.lint(text)}, text)

    def test_tool_footer_in_a_draft(self):
        pr = "## สิ่งที่เปลี่ยน\n- เพิ่ม offline mode\n\n🤖 Generated with [Claude Code](https://claude.com/claude-code)"
        self.assertIn(("AI20", "warn"), self.lint(pr))
        for text in ("ทดสอบด้วย Claude Code แล้วผ่าน", "Co-Authored-By: Claude <noreply@anthropic.com>"):
            self.assertNotIn("AI20", {r for r, _ in self.lint(text)}, text)

    def test_inflected_english(self):
        self.assertIn(("TR19", "info"), self.lint("แก้ bugs 3 ตัวแล้ว"))
        self.assertIn(("TR19", "info"), self.lint("merged แล้ว รอ QA"))
        for text in ("แก้บั๊ก 3 ตัวแล้ว", "deploy ขึ้น testing แล้ว", "ดู logs ใน Grafana",
                     "กดปุ่ม View comments แล้วไม่ขึ้น", "ไปที่ Settings > Notifications"):
            self.assertNotIn("TR19", {r for r, _ in self.lint(text)}, text)


if __name__ == "__main__":
    unittest.main()
