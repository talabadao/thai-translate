"""Tests for the Stop gate (skills/thai-writing/scripts/thai_gate.py).

Run: python3 -m unittest discover -s tests -v
"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "thai-writing" / "scripts"))

import thai_gate as gate  # noqa: E402
import thai_native as tn  # noqa: E402

SLASH = ("พี่ต้น รบกวนช่วย review PR #231 หน่อย ด่วนมาก เพราะต้อง merge ก่อน code freeze บ่าย 3 วันนี้ "
         "ถ้ามีจุดไหนต้องแก้ ทักมาได้เลย จะรีบแก้ให้ทันค่ะ/ครับ ขอบคุณมาก")
CLEAN = ("รับทราบครับ เดี๋ยวผมดู log ของ payment service ก่อน แล้วจะอัปเดตในเธรดนี้ภายในบ่ายสามครับ "
         "ขอบคุณครับ")


class GateBase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.old = {k: os.environ.get(k) for k in ("CLAUDE_PLUGIN_DATA", "THAI_NATIVE_HOME")}
        os.environ["CLAUDE_PLUGIN_DATA"] = self.tmp.name
        os.environ["THAI_NATIVE_HOME"] = self.tmp.name
        self.cfg = dict(tn.DEFAULTS)

    def tearDown(self):
        for k, v in self.old.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        self.tmp.cleanup()

    def gate(self, text, session="s1", **extra):
        payload = {"last_assistant_message": text, "session_id": session}
        payload.update(extra)
        return gate.stop_gate(payload, self.cfg, tn)


class StopGateTests(GateBase):
    def test_slash_particle_blocks(self):
        out = self.gate(SLASH)
        self.assertEqual(out["decision"], "block")
        self.assertIn("ค่ะ/ครับ", out["reason"])

    def test_clean_reply_is_silent(self):
        self.assertIsNone(self.gate(CLEAN))

    def test_explaining_particles_is_silent(self):
        text = ("คำลงท้าย ครับ/ค่ะ ใช้ตามเพศของผู้พูด ในแชตทีมใส่ครั้งเดียวท้ายข้อความก็พอ "
                "ไม่ต้องใส่ทุกประโยค ตัวอย่างเช่นข้อความถึงหัวหน้า")
        self.assertIsNone(self.gate(text))

    def test_tool_footer_in_a_draft_blocks(self):
        text = ("## สิ่งที่เปลี่ยน\n- เพิ่ม offline mode เก็บตะกร้าสินค้าใน SQLite และ sync กลับ server เมื่อออนไลน์\n"
                "- unit test ครบแล้ว ยังไม่ได้ทดสอบบน Android 10 ลงไป\n\n"
                "🤖 Generated with [Claude Code](https://claude.com/claude-code)\n\n"
                "https://claude.ai/code/session_0123456789")
        out = self.gate(text)
        self.assertEqual(out["decision"], "block")
        self.assertIn("ลายเซ็นของเครื่องมือ", out["reason"])
        # the user pasted a PR that already has the footer: not the reply's doing
        self.assertEqual(gate.footer_findings(text, text, "แปล PR นี้\n\n🤖 Generated with [Claude Code](x)"), [])
        # talking about the footer in a sentence is fine
        self.assertIsNone(self.gate("บรรทัด Generated with Claude Code ใส่เฉพาะ PR ที่ Claude สร้างเอง "
                                    "ส่วนร่างที่ผู้ใช้เอาไปวางเองไม่ต้องมี เพราะทีมจะเห็นว่าเป็นข้อความอัตโนมัติ"))

    def test_code_and_tables_are_ignored(self):
        text = ("ตัวอย่างโค้ดนี้แสดงข้อความภาษาไทย\n```\nprint('ขอบคุณครับ/ค่ะ')\n```\n"
                "| persona | ขอบคุณครับ/ค่ะ |\nเอาไปใช้ได้เลยครับ ขอให้สนุกกับการเขียนโปรแกรมนะครับ ทุกคน")
        self.assertIsNone(self.gate(text))

    def test_draft_in_text_fence_is_checked(self):
        # a Slack draft in a copyable block is what the user pastes: gate it like prose
        text = ("ร่างข้อความถึงพี่ต้นอยู่ด้านล่าง\n\n```text\nพี่ต้นครับ/ค่ะ รบกวนช่วย review PR #231 หน่อย "
                "ต้อง merge ก่อนบ่ายสามเพราะ QA รอทดสอบอยู่\n```\n")
        out = self.gate(text)
        self.assertIsNotNone(out)
        self.assertEqual(out["decision"], "block")

    def test_code_fence_with_thai_string_is_not_checked(self):
        text = ("ใช้ฟังก์ชันนี้แสดงข้อความต้อนรับผู้ใช้ใหม่ในหน้าแรกของแอปได้เลย\n"
                "```js\nconst msg = 'ขอบคุณครับ/ค่ะ'\n```\n")
        self.assertIsNone(self.gate(text))

    def test_misspelled_particle_blocks(self):
        text = "ได้เลยนะค่ะ เดี๋ยวส่งไฟล์ให้ภายในวันนี้ ถ้ามีอะไรเพิ่มเติมบอกได้เลยนะคะ ขอบคุณมากค่ะ ทุกคนช่วยกันเต็มที่"
        out = self.gate(text)
        self.assertIsNotNone(out)
        self.assertIn("นะคะ", out["reason"])

    def test_style_warnings_are_not_gated(self):
        # translationese / AI-isms are warnings: never worth a second reply
        text = ("ในการที่จะทำการแก้ไขปัญหาดังกล่าว ทีมงานได้ทำการตรวจสอบอย่างละเอียดถี่ถ้วน "
                "และได้ทำการปรับปรุงระบบให้มีประสิทธิภาพมากยิ่งขึ้น")
        self.assertIsNone(self.gate(text))

    def test_english_and_short_replies_are_silent(self):
        self.assertIsNone(self.gate("Here is the fix for the flaky test."))
        self.assertIsNone(self.gate("ได้ครับ/ค่ะ"))

    def test_retry_is_never_blocked(self):
        self.assertIsNone(self.gate(SLASH, stop_hook_active=True))

    def test_same_reply_blocked_once(self):
        self.assertIsNotNone(self.gate(SLASH))
        self.assertIsNone(self.gate(SLASH))

    def test_session_cap(self):
        blocked = [self.gate(SLASH + " " * i + "จริง", session="cap") for i in range(gate.MAX_BLOCKS_PER_SESSION + 2)]
        self.assertEqual(sum(1 for b in blocked if b), gate.MAX_BLOCKS_PER_SESSION)

    def test_off(self):
        self.cfg["stop_hook"] = "off"
        self.assertIsNone(self.gate(SLASH))

    def test_draft_in_quote_is_checked(self):
        # Claude often shows a draft as a > block: it is what the user pastes
        text = ("ลองส่งแบบนี้ได้เลย\n\n> แม่คะ/ครับ ปีใหม่นี้หนูกลับบ้านไม่ได้จริง ๆ งานยังติดอยู่ "
                "ขอโทษนะที่ไม่ได้กลับไปหา คิดถึงแม่มากเลย\n")
        out = self.gate(text)
        self.assertIsNotNone(out)
        self.assertIn("แม่คะ/ครับ", out["reason"])

    def test_quote_of_users_own_message_is_not_checked(self):
        path = Path(self.tmp.name) / "tq.jsonl"
        prompt = "ช่วยแก้ข้อความนี้หน่อย: ขอบคุณครับ/ค่ะ ที่ช่วยรีวิวให้ เดี๋ยวแก้ตามที่คอมเมนต์ไว้"
        lines = [{"type": "user", "message": {"role": "user", "content": prompt}}]
        path.write_text("\n".join(json.dumps(x, ensure_ascii=False) for x in lines) + "\n", encoding="utf-8")
        text = ("> ขอบคุณครับ/ค่ะ ที่ช่วยรีวิวให้ เดี๋ยวแก้ตามที่คอมเมนต์ไว้\n\n"
                "แก้เป็น: ขอบคุณที่ช่วยรีวิวให้ครับ เดี๋ยวแก้ตามคอมเมนต์แล้วจะแจ้งอีกทีครับ")
        self.assertIsNone(self.gate(text, transcript_path=str(path)))

    def test_reads_transcript_when_field_missing(self):
        path = Path(self.tmp.name) / "t.jsonl"
        lines = [
            {"type": "user", "message": {"role": "user", "content": "ช่วยเขียนข้อความถึงพี่ต้น"}},
            {"type": "assistant", "message": {"role": "assistant", "content": [{"type": "text", "text": SLASH}]}},
        ]
        path.write_text("\n".join(json.dumps(x, ensure_ascii=False) for x in lines) + "\n", encoding="utf-8")
        out = gate.stop_gate({"transcript_path": str(path), "session_id": "t"}, self.cfg, tn)
        self.assertIsNotNone(out)

    def test_transcript_stops_at_this_turns_prompt(self):
        path = Path(self.tmp.name) / "t2.jsonl"
        lines = [
            {"type": "assistant", "message": {"role": "assistant", "content": [{"type": "text", "text": SLASH}]}},
            {"type": "user", "message": {"role": "user", "content": "ok thanks"}},
        ]
        path.write_text("\n".join(json.dumps(x, ensure_ascii=False) for x in lines) + "\n", encoding="utf-8")
        self.assertEqual(gate.last_assistant_text({"transcript_path": str(path)}), "")


class StopHookCliTests(GateBase):
    def run_hook(self, payload):
        import io
        from contextlib import redirect_stdout
        old = sys.stdin
        sys.stdin = io.StringIO(json.dumps(payload, ensure_ascii=False))
        buf = io.StringIO()
        try:
            with redirect_stdout(buf):
                code = tn.main(["hook", "stop"])
        finally:
            sys.stdin = old
        return code, buf.getvalue()

    def test_cli_blocks_once(self):
        code, out = self.run_hook({"session_id": "cli", "last_assistant_message": SLASH})
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["decision"], "block")
        code, out = self.run_hook({"session_id": "cli", "last_assistant_message": SLASH})
        self.assertEqual((code, out.strip()), (0, ""))

    def test_cli_config_off(self):
        import io
        from contextlib import redirect_stdout
        with redirect_stdout(io.StringIO()):
            tn.main(["config", "set", "stop_hook", "off"])
        code, out = self.run_hook({"session_id": "off", "last_assistant_message": SLASH})
        self.assertEqual((code, out.strip()), (0, ""))

    def test_cli_bad_payload_is_silent(self):
        old = sys.stdin
        import io
        sys.stdin = io.StringIO("not json")
        try:
            self.assertEqual(tn.main(["hook", "stop"]), 0)
        finally:
            sys.stdin = old


class GateReviewCases(GateBase):
    """Cases from the 0.2.0 review: drafts for someone else, quotes, explanations, state failures."""
    def test_other_persons_particle_is_not_gated(self):
        self.cfg["particle"] = "ka"
        text = ("ร่างข้อความให้คุณสมชายส่งในกลุ่มทีม\n\nสวัสดีครับทุกคน วันนี้ผมขอแจ้งว่าเลื่อน deploy "
                "ไปพรุ่งนี้สิบโมงนะครับ เจอบั๊กหน้า checkout ที่ต้องแก้ก่อน ขอบคุณครับ")
        self.assertIsNone(self.gate(text))

    def test_explanations_and_quotes_are_not_gated(self):
        cases = [
            "คำว่า นะค่ะ เป็นการสะกดที่ผิดที่เจอบ่อยมากในแชตงาน ที่ถูกคือ นะคะ ส่วนประโยคบอกเล่าใช้ ค่ะ ตามปกติ",
            "- คำถามใช้ คะ (ไม่ใช่ สะดวกไหมค่ะ) ส่วนประโยคบอกเล่าใช้ ค่ะ เช่น รับทราบค่ะ ขอบคุณมากค่ะ ทุกคน",
            "> ขอบคุณนะค่ะ สะดวกไหมค่ะ\nข้อความข้างบนคือที่ลูกค้าส่งมา ตอบกลับได้แบบนี้ครับ รับทราบครับ เดี๋ยวทีมดูให้",
            'ลูกค้าเขียนมาว่า "ขอบคุณนะค่ะ ได้รับของแล้ว" ตอบกลับสั้น ๆ ว่ายินดีครับ ถ้ามีอะไรทักแอดมินได้ตลอดเลยครับ',
        ]
        for text in cases:
            self.assertIsNone(self.gate(text, session="q%d" % len(text)), text)

    def test_statement_with_question_word_is_not_gated(self):
        # "ไม่รู้ทำไมค่ะ" is a statement: ค่ะ is right (RG04 used to autofix it and gate the reply)
        text = ("รับทราบค่ะ build เมื่อคืนพังตอนรัน e2e แต่ไม่รู้ทำไมค่ะ เดี๋ยวเช็ก log อีกรอบ "
                "แล้วจะอัปเดตในเธรดนี้ก่อนเที่ยงค่ะ")
        self.assertIsNone(self.gate(text, session="why"))

    def test_unsaved_state_never_blocks(self):
        bad = Path(self.tmp.name) / "a-file"
        bad.write_text("x", encoding="utf-8")
        os.environ["CLAUDE_PLUGIN_DATA"] = str(bad)  # a file, so the state folder cannot be created
        self.assertIsNone(self.gate(SLASH, session="nostate"))

    def test_state_survives_many_sessions(self):
        for i in range(30):
            self.gate(SLASH + " %d" % i, session="many-%d" % i)
        files = list((Path(self.tmp.name) / "thai-native-stop-gate").glob("*.json"))
        self.assertEqual(len(files), 30)
        for f in files:
            json.loads(f.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
