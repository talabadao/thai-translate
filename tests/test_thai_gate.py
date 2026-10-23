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

    def test_code_and_tables_are_ignored(self):
        text = ("ตัวอย่างโค้ดนี้แสดงข้อความภาษาไทย\n```\nprint('ขอบคุณครับ/ค่ะ')\n```\n"
                "| persona | ขอบคุณครับ/ค่ะ |\nเอาไปใช้ได้เลยครับ ขอให้สนุกกับการเขียนโปรแกรมนะครับ ทุกคน")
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


if __name__ == "__main__":
    unittest.main()
