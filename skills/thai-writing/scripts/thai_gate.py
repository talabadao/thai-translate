"""thai-native Stop gate: catch a few certain errors in Claude's final reply.

Drafts that the user pastes into Slack, LINE or email usually live only in the chat reply, so the
file lint hook (PostToolUse) never sees them. This gate runs on the Stop hook and blocks the stop
once, with a short reason, only for errors that are wrong in every context:

- ครับ/ค่ะ written with a slash (the draft cannot be pasted as is)
- misspelled particles (RG03-RG05), impossible tone marks (SP04), and any other rule in GATE_RULES
  (never on quote or table lines, quoted spans, or lines that discuss particles or spelling)
- a tool footer ("🤖 Generated with Claude Code", plus the session link) in a draft the user pastes:
  the attribution setting is for PRs and commits Claude creates, and in the bench it overrode the
  skill's rule in 3 of 70 answers (lint AI20 only warns)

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

# RG01 (particle ≠ config) stays in lint only: a draft written for someone else may rightly use the
# other particle. RG17 (slash) has its own check below.
GATE_RULES = ("RG03", "RG04", "RG05", "SP04")
MAX_TEXT_CHARS = 30000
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


# a line that discusses spelling or particles ("คำว่า นะค่ะ สะกดผิด", "(ไม่ใช่ สะดวกไหมค่ะ)")
DISCUSS_RX = re.compile(r"คำว่า|สะกด|ที่ถูก|ไม่ใช่|ผิดรูป|คำลงท้าย|ลงท้าย|particle", re.I)
QUOTED_RX = re.compile(r"\"[^\"\n]*\"|“[^”\n]*”|«[^»\n]*»|'[^'\n]{2,}'")


# a line next to a `>` block that says the block is someone else's text, not a draft
OTHERS_QUOTE_RX = re.compile(r"ส่งมา|เขียนมา|พิมพ์มา|ทักมา|ถามมา|ต้นฉบับ|ข้อความเดิม|ฉบับเดิม|ก่อนแก้|ที่คุณเขียน|"
                             r"ของลูกค้า|ลูกค้าเขียน|\boriginal\b|\bbefore\b", re.I)


def _others_quote_lines(lines: list, user_flat: str) -> set:
    """Indexes of `>` lines that quote someone else: the user's own message, or a block whose
    neighbouring line says so ("ข้อความข้างบนคือที่ลูกค้าส่งมา", "ต้นฉบับ:")."""
    out = set()
    i = 0
    while i < len(lines):
        if not lines[i].lstrip().startswith(">"):
            i += 1
            continue
        j = i
        while j < len(lines) and lines[j].lstrip().startswith(">"):
            j += 1
        before = next((lines[k] for k in range(i - 1, -1, -1) if lines[k].strip()), "")
        after = next((lines[k] for k in range(j, len(lines)) if lines[k].strip()), "")
        if OTHERS_QUOTE_RX.search(before) or OTHERS_QUOTE_RX.search(after):
            out.update(range(i, j))
        else:
            for k in range(i, j):
                flat = re.sub(r"\s+", "", lines[k].lstrip().lstrip("> "))
                if len(flat) >= 6 and flat[:60] in user_flat:
                    out.add(k)
        i = j
    return out


def gate_view(masked: str, user_text: str = "") -> str:
    """Blank (keeping offsets) what the gate must not judge: table lines, lines that discuss
    particles or spelling, quoted spans and `>` lines that quote someone else (the user's message,
    or a block introduced as another person's text). Other `>` lines are drafts the user will
    paste, so they are checked like prose."""
    def blank(m):
        return re.sub(r"[^\n]", " ", m.group(0))
    lines = masked.split("\n")
    others = _others_quote_lines(lines, re.sub(r"\s+", "", user_text or ""))
    out = []
    for idx, line in enumerate(lines):
        stripped = line.lstrip()
        if idx in others:
            out.append(" " * len(line))
            continue
        if stripped.startswith(">"):
            body = stripped.lstrip("> ")
            line = " " * (len(line) - len(body)) + body
            stripped = body
        if stripped.startswith("|") or DISCUSS_RX.search(line):
            out.append(" " * len(line))
        else:
            out.append(QUOTED_RX.sub(blank, line))
    return "\n".join(out)


# verbs/nouns right before the slash form when the reply talks about the particle
TALK_BEFORE_RX = re.compile(r"(?:ใส่|ปรับ|ใช้|เติม|เปลี่ยน|เลือก|มี|คำว่า|ลงท้าย(?:ด้วย)?|แบบ|เช่น)\s*[\"“'«(]?\s*$")


def _thai_count(text: str) -> int:
    return sum(1 for ch in text if "฀" <= ch <= "๿")


def _transcript_tail(payload: dict) -> list:
    path = payload.get("transcript_path")
    if not isinstance(path, str) or not path:
        return []
    try:
        with open(path, "rb") as fh:
            fh.seek(0, os.SEEK_END)
            size = fh.tell()
            fh.seek(max(0, size - 400000))
            return fh.read().decode("utf-8", "replace").splitlines()
    except OSError:
        return []


def _entry_text(entry: dict, kind: str) -> str:
    content = (entry.get("message") or {}).get("content")
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == kind)
    return ""


def last_assistant_text(payload: dict, tail=None) -> str:
    """The final assistant text of this turn: the documented `last_assistant_message` field,
    else the last assistant entry with text in the transcript (written asynchronously, may lag)."""
    msg = payload.get("last_assistant_message")
    if isinstance(msg, str) and msg.strip():
        return msg
    if isinstance(msg, dict):
        parts = [b.get("text", "") for b in msg.get("content", []) if isinstance(b, dict)]
        if any(parts):
            return "\n".join(parts)
    for line in reversed(_transcript_tail(payload) if tail is None else tail):
        try:
            entry = json.loads(line)
        except ValueError:
            continue
        if entry.get("type") == "user" and not _is_tool_result(entry):
            return ""  # reached the prompt of this turn without assistant text
        if entry.get("type") != "assistant":
            continue
        text = _entry_text(entry, "text")
        if text.strip():
            return text
    return ""


def last_user_text(payload: dict, tail=None) -> str:
    """The user's prompt of this turn ('' if the transcript is unavailable)."""
    for line in reversed(_transcript_tail(payload) if tail is None else tail):
        try:
            entry = json.loads(line)
        except ValueError:
            continue
        if entry.get("type") == "user" and not _is_tool_result(entry):
            return _entry_text(entry, "text")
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
        if line.lstrip().startswith("|"):
            continue  # tables often show both personas on purpose
        if ABOUT_PARTICLES_RX.search(SLASH_RX.sub(" ", line)):
            continue
        m = SLASH_RX.search(line)
        if TALK_BEFORE_RX.search(line[max(0, m.start() - 16):m.start()]):
            continue  # "ไม่ได้ใส่ ครับ/ค่ะ", "ปรับ ค่ะ/ครับ ตาม…": talking about the particle
        raw = lines_raw[i] if i < len(lines_raw) else line
        lo, hi = max(0, m.start() - 24), min(len(raw), m.end() + 6)
        out.append((i + 1, raw[lo:hi].strip()))
    return out


# the attribution footer Claude Code adds to PRs it creates; quoted from the user's message: fine
FOOTER_RX = re.compile(r"^[ \t]*(?:🤖[ \t]*)?Generated with \[?Claude Code\b", re.M)


def footer_findings(text: str, view: str, user_text: str = "") -> list:
    """(line_no, excerpt) for a tool footer line in the reply (not when the user's message has one)."""
    if FOOTER_RX.search(user_text or ""):
        return []
    lines_raw = text.split("\n")
    out = []
    for i, line in enumerate(view.split("\n")):
        if FOOTER_RX.search(line):
            raw = lines_raw[i] if i < len(lines_raw) else line
            out.append((i + 1, raw.strip()[:60]))
    return out


def _state_dir() -> Path:
    data_dir = os.environ.get("CLAUDE_PLUGIN_DATA") or ""
    if "${" in data_dir:
        data_dir = ""
    return Path(data_dir or tempfile.gettempdir()) / "thai-native-stop-gate"


def _allow_block(session_id: str, digest: str) -> bool:
    """Block at most once per reply and MAX_BLOCKS_PER_SESSION times per session.
    One small file per session, replaced atomically; if the state cannot be saved, do not block
    (an unsaved block could repeat forever)."""
    folder = _state_dir()
    now = time.time()
    path = folder / (hashlib.sha1(session_id.encode("utf-8", "replace")).hexdigest()[:20] + ".json")
    try:
        entry = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
        if not isinstance(entry, dict):
            entry = {}
    except Exception:
        entry = {}
    seen = entry.get("seen") if isinstance(entry.get("seen"), list) else []
    try:
        n = int(entry.get("n", 0))
    except (TypeError, ValueError):
        n = 0
    if digest in seen or n >= MAX_BLOCKS_PER_SESSION:
        return False
    entry = {"n": n + 1, "seen": (seen + [digest])[-20:], "ts": now}
    try:
        folder.mkdir(parents=True, exist_ok=True)
        tmp = folder / (".%s.%d.tmp" % (path.stem, os.getpid()))
        tmp.write_text(json.dumps(entry), encoding="utf-8")
        os.replace(str(tmp), str(path))
    except Exception:
        return False
    try:  # prune sessions older than STATE_MAX_AGE
        for old in folder.glob("*.json"):
            if now - old.stat().st_mtime > STATE_MAX_AGE:
                old.unlink()
    except Exception:
        pass
    return True


def gate_findings(text: str, cfg: dict, tn, user_text: str = "") -> list:
    """List of report lines for certain errors in `text` (empty when nothing to gate).
    A draft inside a ```text block is checked like prose: it is what the user will paste."""
    text = tn.unwrap_prose_fences(text)
    masked = tn.mask_non_prose(text)
    if _thai_count(masked) < MIN_THAI_CHARS:
        return []
    view = gate_view(masked, user_text)
    reports = []
    for line_no, excerpt in slash_findings(text, view):
        reports.append("- บรรทัด %d «%s»: ครับ/ค่ะ แบบมีทับ เอาไปวางใช้ไม่ได้ → ใช้คำเดียวตามที่ผู้ใช้ใช้ "
                       "ถ้ายังไม่รู้ ให้ตัดคำลงท้ายออกแล้วสุภาพด้วยคำอื่น (รบกวน…หน่อย, ขอบคุณมาก)"
                       % (line_no, excerpt))
    for line_no, excerpt in footer_findings(text, view, user_text):
        reports.append("- บรรทัด %d «%s»: ลายเซ็นของเครื่องมือในร่างที่ผู้ใช้จะเอาไปวางเอง → ตัดบรรทัดนี้และลิงก์ session "
                       "ที่ตามมาออก (ใส่เฉพาะ PR หรือ commit ที่ Claude สร้างเองด้วยเครื่องมือ)" % (line_no, excerpt))
    try:
        register = tn._effective_register(cfg, "")
        findings, _ = tn.lint_text(view, cfg, register, "")
    except Exception:
        findings = []
    seen = set()
    for f in findings:
        if f.rule not in GATE_RULES or f.severity != "error" or (f.rule, f.line) in seen:
            continue
        seen.add((f.rule, f.line))
        lines = text.split("\n")
        excerpt = lines[f.line - 1].strip()[:60] if 0 < f.line <= len(lines) else f.excerpt
        reports.append("- บรรทัด %d «%s»: %s%s" % (f.line, excerpt, f.message, (" → " + f.fix) if f.fix else ""))
    return reports[:MAX_REPORTS]


def stop_gate(payload: dict, cfg: dict, tn) -> dict | None:
    """Hook output for the Stop event, or None to stay silent."""
    if cfg.get("stop_hook", "auto") == "off":
        return None
    if payload.get("stop_hook_active"):
        return None
    tail = None if payload.get("last_assistant_message") else _transcript_tail(payload)
    text = last_assistant_text(payload, tail)[:MAX_TEXT_CHARS]
    if not text or _thai_count(text) < MIN_THAI_CHARS:
        return None
    if tail is None and ">" in text:
        tail = _transcript_tail(payload)
    reports = gate_findings(text, cfg, tn, last_user_text(payload, tail or []))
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
