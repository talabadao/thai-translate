"""thai-native Stop gate: catch a few certain errors in Claude's final reply.

Drafts that the user pastes into Slack, LINE or email usually live only in the chat reply, so the
file lint hook (PostToolUse) never sees them. This gate runs on the Stop hook and blocks the stop
once, with a short reason, only for errors that are wrong in every context:

- ครับ/ค่ะ written with a slash (the draft cannot be pasted as is)
- a particle that contradicts the configured one (RG01), misspelled particles (RG03-RG05),
  impossible tone marks (SP04), and any other rule listed in GATE_RULES

Style warnings are never gated: a false positive here costs the user a second reply.
Silent (prints nothing) when the reply has little Thai, when the stop is already a retry
(stop_hook_active), after MAX_BLOCKS_PER_SESSION blocks, or when stop_hook=off.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import tempfile
import time
from pathlib import Path

GATE_RULES = ("RG01", "RG03", "RG04", "RG05", "SP04")  # RG17 (slash) has its own check below
MIN_THAI_CHARS = 40
MAX_BLOCKS_PER_SESSION = 3
STATE_MAX_AGE = 7 * 24 * 3600
MAX_REPORTS = 4

# ครับ/ค่ะ · ค่ะ/ครับ · ครับ / คะ (one male and one female form; ค่ะ/คะ lists spellings)
SLASH_RX = re.compile(r"(?:ครับ\s*/\s*(?:ค่ะ|คะ)|(?:ค่ะ|คะ)\s*/\s*ครับ)(?![ก-๙]|\s*/)")
# a line that talks about particles (explanations, settings) rather than using one
ABOUT_PARTICLES_RX = re.compile(
    r"คำลงท้าย|ลงท้าย|particle|persona|ตั้งค่า|เลือก|แบบมีทับ|ใส่\s*(?:ครับ|ค่ะ)|ใช้\s*(?:ครับ|ค่ะ)|"
    r"หรือ\s*(?:ครับ|ค่ะ)|(?:ครับ|ค่ะ)\s*หรือ", re.I)


# verbs/nouns right before the slash form when the reply talks about the particle
TALK_BEFORE_RX = re.compile(r"(?:ใส่|ปรับ|ใช้|เติม|เปลี่ยน|เลือก|มี|คำว่า|ลงท้าย(?:ด้วย)?|แบบ|เช่น)\s*[\"“'«(]?\s*$")


def _thai_count(text: str) -> int:
    return sum(1 for ch in text if "฀" <= ch <= "๿")


def last_assistant_text(payload: dict) -> str:
    """The final assistant text of this turn: the documented `last_assistant_message` field,
    else the last assistant entry with text in the transcript (written asynchronously, may lag)."""
    msg = payload.get("last_assistant_message")
    if isinstance(msg, str) and msg.strip():
        return msg
    if isinstance(msg, dict):
        parts = [b.get("text", "") for b in msg.get("content", []) if isinstance(b, dict)]
        if any(parts):
            return "\n".join(parts)
    path = payload.get("transcript_path")
    if not isinstance(path, str) or not path:
        return ""
    try:
        with open(path, "rb") as fh:
            fh.seek(0, os.SEEK_END)
            size = fh.tell()
            fh.seek(max(0, size - 400000))
            tail = fh.read().decode("utf-8", "replace").splitlines()
    except OSError:
        return ""
    for line in reversed(tail):
        try:
            entry = json.loads(line)
        except ValueError:
            continue
        if entry.get("type") == "user" and not _is_tool_result(entry):
            return ""  # reached the prompt of this turn without assistant text
        if entry.get("type") != "assistant":
            continue
        content = (entry.get("message") or {}).get("content")
        if isinstance(content, str) and content.strip():
            return content
        if isinstance(content, list):
            texts = [b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == "text"]
            if any(t.strip() for t in texts):
                return "\n".join(texts)
    return ""


def _is_tool_result(entry: dict) -> bool:
    content = (entry.get("message") or {}).get("content")
    return isinstance(content, list) and any(isinstance(b, dict) and b.get("type") == "tool_result"
                                             for b in content)


def slash_findings(text: str, masked: str) -> list:
    """(line_no, excerpt) for ครับ/ค่ะ written with a slash on lines that use, not discuss, it."""
    out = []
    lines_masked = masked.split("\n")
    lines_raw = text.split("\n")
    for i, line in enumerate(lines_masked):
        if not SLASH_RX.search(line):
            continue
        stripped = line.lstrip()
        if stripped.startswith("|") or stripped.startswith(">"):
            continue  # tables and quotes often show both personas on purpose
        if ABOUT_PARTICLES_RX.search(SLASH_RX.sub(" ", line)):
            continue
        m = SLASH_RX.search(line)
        if TALK_BEFORE_RX.search(line[max(0, m.start() - 16):m.start()]):
            continue  # "ไม่ได้ใส่ ครับ/ค่ะ", "ปรับ ค่ะ/ครับ ตาม…": talking about the particle
        raw = lines_raw[i] if i < len(lines_raw) else line
        lo, hi = max(0, m.start() - 24), min(len(raw), m.end() + 6)
        out.append((i + 1, raw[lo:hi].strip()))
    return out


def _state_path() -> Path:
    data_dir = os.environ.get("CLAUDE_PLUGIN_DATA") or ""
    if "${" in data_dir:
        data_dir = ""
    return Path(data_dir or tempfile.gettempdir()) / "thai-native-stop-gate.json"


def _allow_block(session_id: str, digest: str) -> bool:
    """Block at most once per reply and MAX_BLOCKS_PER_SESSION times per session."""
    path = _state_path()
    now = time.time()
    try:
        state = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
        if not isinstance(state, dict):
            state = {}
    except Exception:
        state = {}
    state = {k: v for k, v in state.items()
             if isinstance(v, dict) and now - float(v.get("ts", 0)) < STATE_MAX_AGE}
    entry = state.get(session_id) or {"n": 0, "seen": [], "ts": now}
    if digest in entry.get("seen", []) or int(entry.get("n", 0)) >= MAX_BLOCKS_PER_SESSION:
        return False
    entry["n"] = int(entry.get("n", 0)) + 1
    entry["seen"] = (entry.get("seen", []) + [digest])[-20:]
    entry["ts"] = now
    state[session_id] = entry
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(state), encoding="utf-8")
    except Exception:
        pass
    return True


def gate_findings(text: str, cfg: dict, tn) -> list:
    """List of report lines for certain errors in `text` (empty when nothing to gate)."""
    masked = tn.mask_non_prose(text)
    if _thai_count(masked) < MIN_THAI_CHARS:
        return []
    reports = []
    for line_no, excerpt in slash_findings(text, masked):
        reports.append("- บรรทัด %d «%s»: ครับ/ค่ะ แบบมีทับ เอาไปวางใช้ไม่ได้ → ใช้คำเดียวตามที่ผู้ใช้ใช้ "
                       "ถ้ายังไม่รู้ ให้ตัดคำลงท้ายออกแล้วสุภาพด้วยคำอื่น (รบกวน…หน่อย, ขอบคุณมาก)"
                       % (line_no, excerpt))
    try:
        register = tn._effective_register(cfg, "")
        findings, _ = tn.lint_text(text, cfg, register, "")
    except Exception:
        findings = []
    seen = set()
    for f in findings:
        if f.rule not in GATE_RULES or f.severity != "error" or (f.rule, f.line) in seen:
            continue
        seen.add((f.rule, f.line))
        reports.append("- บรรทัด %d «%s»: %s%s" % (f.line, f.excerpt, f.message, (" → " + f.fix) if f.fix else ""))
    return reports[:MAX_REPORTS]


def stop_gate(payload: dict, cfg: dict, tn) -> dict | None:
    """Hook output for the Stop event, or None to stay silent."""
    if cfg.get("stop_hook", "auto") == "off":
        return None
    if payload.get("stop_hook_active"):
        return None
    text = last_assistant_text(payload)
    if not text or _thai_count(text) < MIN_THAI_CHARS:
        return None
    reports = gate_findings(text, cfg, tn)
    if not reports:
        return None
    digest = hashlib.sha1(text.encode("utf-8")).hexdigest()
    if not _allow_block(str(payload.get("session_id") or "no-session"), digest):
        return None
    # The retry's text is what non-interactive callers (claude -p, SDK) keep as the result, so the
    # retry must always carry the whole answer, even when the flagged spot was only in a closing line.
    reason = ("thai-native ตรวจคำตอบล่าสุดแล้วพบจุดที่ผิดแน่ในภาษาไทย:\n%s\n"
              "ส่งคำตอบใหม่ทั้งชิ้นที่แก้จุดนี้แล้ว โดยให้ร่างหรือเนื้อหาที่ผู้ใช้ขออยู่ครบในคำตอบใหม่ "
              "ไม่ต้องอธิบายว่าแก้อะไร ถ้าจุดนั้นเป็นการพูดถึงคำลงท้ายโดยตรง ส่งคำตอบเดิมทั้งชิ้นได้เลย") % "\n".join(reports)
    return {"decision": "block", "reason": reason}
