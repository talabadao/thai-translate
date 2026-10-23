#!/usr/bin/env python3
"""thai-native accuracy checks (standard library only, Python 3.8+).

Subcommands of thai_native.py (registered in its build_parser):

  check-source  Compare a Thai translation with its source: numbers, code, URLs, placeholders,
                markdown structure, negation, modality, length, glossary policy and term
                consistency. Deterministic, no model calls. Precision first: unsure → info.
  compare       Keep-or-revert gate for one refinement pass (research 09 §8 P2): paragraph-
                aligned draft vs revision, change ratio, lint before/after, meaning drift and,
                with --source, check-source findings before/after.
"""

from __future__ import annotations

import difflib
import hashlib
import json
import os
import re
import sys
from collections import Counter
from pathlib import Path

# `python3 thai_native.py …` runs that file as __main__; importing it again by name would build a
# second copy whose globals (--project-dir, --plugin-option) main() never set
_MAIN = sys.modules.get("__main__")
if "thai_native" not in sys.modules and _MAIN is not None and \
        os.path.basename(getattr(_MAIN, "__file__", "") or "") == "thai_native.py":
    sys.modules["thai_native"] = _MAIN
import thai_native as tn  # noqa: E402


class _LazyRe(object):
    """re.compile on first use: thai_native imports this module for every command (hooks
    included) to register check-source/compare, and ~80 patterns cost ~8 ms to compile."""
    __slots__ = ("_args", "_rx")

    def __init__(self, *args):
        self._args, self._rx = args, None

    def __getattr__(self, name):
        if self._rx is None:
            self._rx = re.compile(*self._args)
        return getattr(self._rx, name)


TH = tn.THAI_CHAR_CLASS
THAI_DIGITS = str.maketrans("๐๑๒๓๔๕๖๗๘๙", "0123456789")
SEVERITY_ORDER = {"error": 0, "warn": 1, "info": 2}


class Issue(object):
    """One check-source finding. `key` identifies it across two runs (compare); `needle` is the
    target-side text whose loss caused it (used to find the paragraph a revision broke)."""
    __slots__ = ("rule", "severity", "category", "line", "src_line", "excerpt", "message", "fix",
                 "key", "needle")

    def __init__(self, rule, severity, message, excerpt="", line=0, src_line=0, fix="",
                 category="accuracy", key=None, needle=""):
        self.rule, self.severity, self.message, self.excerpt = rule, severity, message, excerpt
        self.line, self.src_line, self.fix, self.category = line, src_line, fix, category
        self.key = key or (rule, message)
        self.needle = needle

    def as_dict(self):
        d = {k: getattr(self, k) for k in self.__slots__}
        d["key"] = list(d["key"])
        return d


# --------------------------------------------------------------------------- blocks

class Block(object):
    __slots__ = ("start", "end", "line", "end_line", "text")

    def __init__(self, start, end, line, end_line, text):
        self.start, self.end, self.line, self.end_line, self.text = start, end, line, end_line, text


def split_blocks(text: str) -> list:
    """Paragraphs = runs of non-blank lines. A blank line inside a fenced code block does not
    end the paragraph."""
    blocks, cur, fence, pos = [], None, None, 0
    for i, line in enumerate(text.split("\n")):
        start, end = pos, pos + len(line)
        pos = end + 1
        st = line.strip()
        in_fence = fence is not None
        if fence is None and (st.startswith("```") or st.startswith("~~~")):
            fence = st[:3]
        elif fence is not None and st.startswith(fence):
            fence = None
        if not st and not in_fence:
            if cur:
                blocks.append(cur)
                cur = None
            continue
        if cur is None:
            cur = [start, end, i + 1, i + 1]
        else:
            cur[1], cur[3] = end, i + 1
    if cur:
        blocks.append(cur)
    return [Block(s, e, l1, l2, text[s:e]) for s, e, l1, l2 in blocks]


_HR_RX = _LazyRe(r"^[ \t]*(?:-{3,}|\*{3,}|_{3,})[ \t]*$")
_NOTE_HEAD_RX = _LazyRe(r"^[ \t>*_(\[-]*หมายเหตุ|^[ \t>*_(]*ต้นฉบับ(?:ไม่ได้|ไม่มี)")
_FIRST_PERSON_RX = _LazyRe(r"(?:^|(?<=[\s(\"“*]))(?:ผม|ดิฉัน|ฉัน)(?=[" + TH + r" ])")
_META_RX = _LazyRe(r"แปล|ต้นฉบับ|คงคำ|ใช้คำ|เลือกใช้|เลี่ยง|เขียน|ใส่|เพิ่ม|ตัด|โทน|ระดับภาษา|"
                      r"ภาษาอังกฤษ|ย่อหน้า|ร่าง|ปรับ|แตกเป็น")
_SRC_NOTE_RX = _LazyRe(r"^[ \t>*_]*(?:note|nb|p\.?s\.?)\b", re.I | re.M)
_SRC_FIRST_PERSON_RX = _LazyRe(r"\b(?:I|I'm|I've|I'll|I'd|my|me)\b")


def _is_note(block: str, allow_first_person: bool) -> bool:
    if _NOTE_HEAD_RX.match(block):
        return True
    return allow_first_person and bool(_FIRST_PERSON_RX.search(block)) and bool(_META_RX.search(block))


def strip_notes(blocks: list, source: str) -> tuple:
    """Split trailing translator notes ("หมายเหตุ: …", "ผมคงคำว่า … เป็นอังกฤษ") off a translation.
    Returns (kept_blocks, note_blocks). Never strips everything; disabled for a block type the
    source itself has (a source "Note:" paragraph, or first person "I/my")."""
    if _SRC_NOTE_RX.search(source):
        return blocks, []
    allow_fp = not _SRC_FIRST_PERSON_RX.search(source)
    kept = list(blocks)
    notes = []
    while len(kept) > 1:
        last = kept[-1].text
        if _HR_RX.match(last) or _is_note(last, allow_fp):
            notes.insert(0, kept.pop())
        else:
            break
    if notes and not any(not _HR_RX.match(b.text) for b in notes):
        return blocks, []  # only a trailing rule line: nothing to skip
    while kept and _HR_RX.match(kept[-1].text):
        notes.insert(0, kept.pop())
    return kept, notes


def _blank_outside(text: str, blocks: list) -> str:
    """Text with everything outside `blocks` replaced by spaces (newlines kept)."""
    keep = [False] * len(text)
    for b in blocks:
        for i in range(b.start, b.end):
            keep[i] = True
    return "".join(c if (keep[i] or c == "\n") else " " for i, c in enumerate(text))


# --------------------------------------------------------------------------- numbers

_EN_MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August",
              "September", "October", "November", "December"]
_EN_MONTH_ABBR = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
_TH_MONTHS = ["มกราคม", "กุมภาพันธ์", "มีนาคม", "เมษายน", "พฤษภาคม", "มิถุนายน", "กรกฎาคม",
              "สิงหาคม", "กันยายน", "ตุลาคม", "พฤศจิกายน", "ธันวาคม"]
_TH_MONTH_ABBR = ["ม.ค", "ก.พ", "มี.ค", "เม.ย", "พ.ค", "มิ.ย", "ก.ค", "ส.ค", "ก.ย", "ต.ค", "พ.ย", "ธ.ค"]
_MONTH_NUM = {}
for _i, _m in enumerate(_EN_MONTHS):
    _MONTH_NUM[_m] = _i + 1
for _i, _m in enumerate(_EN_MONTH_ABBR):
    _MONTH_NUM[_m] = _i + 1
_MONTH_NUM["Sept"] = 9
for _i, _m in enumerate(_TH_MONTHS):
    _MONTH_NUM[_m] = _i + 1
for _i, _m in enumerate(_TH_MONTH_ABBR):
    _MONTH_NUM[_m] = _i + 1
    _MONTH_NUM[_m + "."] = _i + 1
# full English names except May; abbreviations and May only next to a day/year number
_EN_MONTH_RX = _LazyRe(
    r"\b(?:(" + "|".join(m for m in _EN_MONTHS if m != "May") + r")\b"
    r"|(" + "|".join(_EN_MONTH_ABBR + ["Sept"]) + r")\.?(?=[ \t]?\d)"
    r"|(?<=\d[ \t])(" + "|".join(_EN_MONTH_ABBR + ["Sept"]) + r")\b)")
_TH_MONTH_RX = _LazyRe("|".join(sorted([re.escape(m) for m in _TH_MONTHS] +
                                          [re.escape(m) + r"\.?" for m in _TH_MONTH_ABBR],
                                          key=len, reverse=True)))

_LIST_MARK_RX = _LazyRe(r"^[ \t]*(?:#{1,6}[ \t]+)?(\d+)[.)][ \t]", re.M)
_TIME12_RX = _LazyRe(r"(?<![\d:.])(\d{1,2})(?::([0-5]\d))?[ \t]?([AaPp])\.?[ \t]?[Mm]\b\.?")
_TIME_COLON_RX = _LazyRe(r"(?<![\d:.])([01]?\d|2[0-4]):([0-5]\d)(?![\d:])")
_NUM_RX = _LazyRe(r"(?:(?<=\b[vV])|(?<![A-Za-z0-9_.]))(?<![A-Za-z]-)"
                     r"(\d{1,3}(?:,\d{3})+(?![\d,])|\d+)((?:\.\d+)*)(?![\d])")
_MULT_AFTER_RX = _LazyRe(r"[ \t]?(k|K|M|B|thousand|million|billion|พัน|หมื่น|แสน|ล้าน)(?![A-Za-z])")
_MULTS = {"k": 1e3, "K": 1e3, "thousand": 1e3, "M": 1e6, "million": 1e6, "B": 1e9, "billion": 1e9,
          "พัน": 1e3, "หมื่น": 1e4, "แสน": 1e5, "ล้าน": 1e6}

# Thai number words excuse a "missing" digit (บ่ายสอง for 2 PM, อย่างน้อยหนึ่งคน for at least 1).
# Guards skip words that merely contain one: ห้าม, สามารถ, เรียบร้อย, คู่มือ, พันธมิตร, เดียวกัน
_TH_NUMBER_WORDS = [(value, _LazyRe(rx)) for value, rx in (
    (1, r"หนึ่ง|เดียว(?!กัน)"), (2, r"สอง|คู่(?!มือ|ค้า)|เท่าตัว"), (3, r"สาม(?!ารถ|ัญ)"),
    (4, r"สี่(?!เหลี่ยม)"), (5, r"ห้า(?!ม)"), (6, r"หก(?!ล้ม)"), (7, r"เจ็ด"), (8, r"แปด"),
    (9, r"เก้า(?!อี้)"), (10, r"สิบ"), (11, r"สิบเอ็ด"), (12, r"สิบสอง|เที่ยง(?!ตรง|ธรรม|คืน)"),
    (20, r"ยี่สิบ|สองทุ่ม"), (50, r"ครึ่ง"), (100, r"(?<!เรียบ)ร้อย"), (1000, r"พัน(?!ธ|ธุ์)"),
    (10000, r"หมื่น"), (100000, r"แสน"), (1000000, r"ล้าน"), (0, r"เที่ยงคืน"),
    (13, r"บ่ายโมง"), (14, r"บ่ายสอง"), (15, r"บ่ายสาม"), (16, r"บ่ายสี่|สี่โมงเย็น"),
    (17, r"ห้าโมงเย็น"), (18, r"หกโมงเย็น"), (19, r"ทุ่มนึง|หนึ่งทุ่ม"), (21, r"สามทุ่ม"),
    (22, r"สี่ทุ่ม"), (23, r"ห้าทุ่ม"))]
_EN_NUMBER_WORDS = {
    "zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7,
    "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "twenty": 20, "thirty": 30,
    "forty": 40, "fifty": 50, "hundred": 100, "thousand": 1000, "million": 1000000, "once": 1,
    "twice": 2, "single": 1, "double": 2, "half": 50, "first": 1, "second": 2, "third": 3,
    "dozen": 12, "a couple": 2,
}
_EN_NUMBER_WORD_RX = _LazyRe(r"\b(" + "|".join(sorted(_EN_NUMBER_WORDS, key=len, reverse=True)) + r")\b", re.I)


class Num(object):
    __slots__ = ("display", "keys", "pos")

    def __init__(self, display, keys, pos):
        self.display, self.keys, self.pos = display, frozenset(keys), pos


def _fmt_num(value) -> str:
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    return str(value)


def _int_keys(n: int) -> set:
    keys = {str(n)}
    if 1900 <= n <= 2199:
        keys.add(str(n + 543))    # ค.ศ. → พ.ศ.
    if 2443 <= n <= 2742:
        keys.add(str(n - 543))
    return keys


def extract_numbers(text: str) -> list:
    """Numbers, times and months in (masked) text as Num tokens; two tokens match when their key
    sets intersect (1,000 = 1000, 2026 = 2569, 2 PM = 14.00 = 14:00, Oct = ต.ค. = 10)."""
    s = text.translate(THAI_DIGITS)
    used = []
    out = []

    def free(a, b):
        return not any(a < y and x < b for x, y in used)

    skip = {m.start(1) for m in _LIST_MARK_RX.finditer(s)}
    for m in _TIME12_RX.finditer(s):
        h, mm = int(m.group(1)), m.group(2) or "00"
        if not 1 <= h <= 12:
            continue
        h24 = (h % 12) + (12 if m.group(3) in "Pp" else 0)
        keys = {"t%d:%s" % (h24, mm)}
        if mm == "00":
            keys |= {str(h24), str(h)}
        out.append(Num(m.group(0).strip(), keys, m.start()))
        used.append((m.start(), m.end()))
    for m in _TIME_COLON_RX.finditer(s):
        if not free(m.start(), m.end()):
            continue
        h, mm = int(m.group(1)), m.group(2)
        keys = {"t%d:%s" % (h, mm)}
        if mm == "00":
            keys.add(str(h))
        out.append(Num(m.group(0), keys, m.start()))
        used.append((m.start(), m.end()))
    for m in _NUM_RX.finditer(s):
        if m.start() in skip or not free(m.start(), m.end()):
            continue
        ip, frac = m.group(1).replace(",", ""), m.group(2)
        if frac.count(".") >= 2:            # version 3.5.1
            keys = {"v" + ip + frac}
            value = None
        elif frac:
            dec = frac[1:].rstrip("0")
            norm = (ip.lstrip("0") or "0") + ("." + dec if dec else "")
            keys = {norm}
            value = float(norm)
            if len(ip) <= 2 and len(frac) == 3 and int(ip) <= 24 and int(frac[1:]) < 60:
                keys.add("t%d:%s" % (int(ip), frac[1:]))  # 14.30 น. = 14:30
        else:
            value = int(ip)
            keys = _int_keys(value)
        after = s[m.end():m.end() + 12]
        mult = _MULT_AFTER_RX.match(after)
        if mult and value is not None:
            keys.add(_fmt_num(value * _MULTS[mult.group(1)]))
        if value is not None and float(value).is_integer() and value <= 12:
            before = s[max(0, m.start() - 5):m.start()]
            if re.search(r"บ่าย[ \t]?$", before):
                keys |= {str(int(value) + 12), "t%d:00" % (int(value) + 12)}
            if re.match(r"[ \t]?ทุ่ม", after):
                keys |= {str(int(value) + 18), "t%d:00" % (int(value) + 18)}
        out.append(Num(m.group(0), keys, m.start()))
    for rx in (_EN_MONTH_RX, _TH_MONTH_RX):
        for m in rx.finditer(s):
            name = m.group(0).rstrip(".") if rx is _EN_MONTH_RX else m.group(0)
            num = _MONTH_NUM.get(name) or _MONTH_NUM.get(name.rstrip("."))
            if num:
                # month key only: with the bare number too, "March 5" ↔ "3 พ.ค." would match crosswise
                out.append(Num(m.group(0), {"m%d" % num}, m.start()))
    out.sort(key=lambda n: n.pos)
    return out


def match_numbers(src: list, tgt: list) -> tuple:
    """Greedy multiset match. Returns (missing source tokens, extra target tokens)."""
    free_t = list(tgt)
    missing = []
    for n in src:
        for i, t in enumerate(free_t):
            if n.keys & t.keys:
                del free_t[i]
                break
        else:
            missing.append(n)
    return missing, free_t


def _thai_word_values(text: str) -> set:
    return {value for value, rx in _TH_NUMBER_WORDS if rx.search(text)}


def _num_values(n: Num) -> set:
    vals = set()
    for k in n.keys:
        if re.match(r"^\d+(?:\.\d+)?$", k):
            vals.add(float(k))
        elif k.startswith("t"):
            vals.add(float(k[1:].split(":")[0]))
    return vals


# --------------------------------------------------------------------------- protected tokens

_FENCE_RX = _LazyRe(r"^[ \t]*(```|~~~)[^\n]*\n(.*?)^[ \t]*\1[ \t]*$", re.M | re.S)
_INLINE_RX = _LazyRe(r"`([^`\n]+)`")
_URL_RX = _LazyRe(r"https?://[^\s<>()\[\]\"'`" + TH + r"]+")
# ASCII boundaries throughout: Python's \w and \b treat Thai letters as word characters, and Thai
# text often touches a token (ทัก@fern, เรื่องMOB-412)
_EMAIL_RX = _LazyRe(r"(?<![A-Za-z0-9._%+-])[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+")
_PLACEHOLDER_RX = _LazyRe(
    r"\{\{[ \t]*[^{}\n]{1,40}?[ \t]*\}\}|\{[A-Za-z_][A-Za-z0-9_.\-]*\}|\{\d+\}"
    r"|%(?:\d+\$)?[-+0#]?\d*(?:\.\d+)?[sdifuxXeEgGc@](?![A-Za-z])|%\([A-Za-z_][A-Za-z0-9_]*\)[sd]"
    r"|\$\{[A-Za-z_][A-Za-z0-9_]*\}|\$[A-Z_][A-Z0-9_]+(?![A-Za-z0-9_])")
_TAG_RX = _LazyRe(r"</?[A-Za-z][\w-]*(?:[ \t][^<>\n]*)?/?>")
_MENTION_RX = _LazyRe(r"(?<![A-Za-z0-9_.@/])@[A-Za-z0-9_](?:[A-Za-z0-9_.\-]*[A-Za-z0-9_])?")
_TICKET_RX = _LazyRe(r"(?<![A-Za-z0-9\-])([A-Z][A-Z0-9]{1,9})-(\d+)(?![A-Za-z0-9])")
_NOT_TICKETS = {"UTF", "ISO", "SHA", "MD", "AES", "RSA", "GPT", "COVID", "HTTP", "TLS", "SSL", "IPV",
                "ES", "ECMA", "RFC", "CVE", "ARM", "X", "PEP", "WCAG", "OWASP", "IEEE", "ANSI", "HTML"}
_COMMENT_LINE_RX = _LazyRe(r"^\s*(?:#|//|--|/\*|\*|<!--)")


def _norm_code(code: str) -> str:
    return "\n".join(l.rstrip() for l in code.strip("\n").split("\n")).strip("\n")


def _strip_comments(code: str) -> str:
    return "\n".join(l for l in code.split("\n") if not _COMMENT_LINE_RX.match(l)).strip()


def _blank(m):
    return re.sub(r"[^\n]", " ", m.group(0))


def protected_tokens(text: str) -> dict:
    """Things a translation must carry over unchanged."""
    out = {"code_block": [], "inline": [], "url": [], "email": [], "placeholder": [], "tag": [],
           "mention": [], "ticket": []}
    for m in _FENCE_RX.finditer(text):
        out["code_block"].append((_norm_code(m.group(2)), m.start()))
    rest = _FENCE_RX.sub(_blank, text)
    for m in _INLINE_RX.finditer(rest):
        out["inline"].append((m.group(1).strip(), m.start()))
    rest = _INLINE_RX.sub(_blank, rest)
    for m in _URL_RX.finditer(rest):
        out["url"].append((m.group(0).rstrip(".,;:!?"), m.start()))
    rest = _URL_RX.sub(_blank, rest)
    for m in _EMAIL_RX.finditer(rest):
        out["email"].append((m.group(0).rstrip("."), m.start()))
    rest = _EMAIL_RX.sub(_blank, rest)
    for m in _PLACEHOLDER_RX.finditer(rest):
        out["placeholder"].append((m.group(0), m.start()))
    rest = _PLACEHOLDER_RX.sub(_blank, rest)
    for m in _TAG_RX.finditer(rest):
        out["tag"].append((m.group(0), m.start()))
    for m in _MENTION_RX.finditer(rest):
        out["mention"].append((m.group(0), m.start()))
    for m in _TICKET_RX.finditer(rest):
        if m.group(1) not in _NOT_TICKETS:
            out["ticket"].append((m.group(0), m.start()))
    return out


# --------------------------------------------------------------------------- markdown structure

def md_structure(text: str) -> dict:
    prose = _FENCE_RX.sub(_blank, text)
    lists = len(re.findall(r"^[ \t]*(?:[-*+•]|\d+[.)])[ \t]+\S", prose, re.M))
    for m in re.finditer("•", prose):  # inline "• a • b" items in one line
        if prose[prose.rfind("\n", 0, m.start()) + 1:m.start()].strip():
            lists += 1
    rows = [l for l in re.findall(r"^[ \t]*\|.*\|[ \t]*$", prose, re.M)
            if not re.match(r"^[ \t]*\|?[ \t:|-]*-{3,}[ \t:|-]*$", l)]
    return {
        "heading": len(re.findall(r"^[ \t]{0,3}#{1,6}[ \t]+\S", prose, re.M)),
        "list": lists,
        "table_row": len(rows),
        "link": len(re.findall(r"(?<!!)\[[^\]\n]+\]\([^)\s]+\)", prose)),
        "image": len(re.findall(r"!\[[^\]\n]*\]\([^)\s]+\)", prose)),
    }


# --------------------------------------------------------------------------- negation / modality

# (id, English pattern, Thai markers, weak Thai markers, severity, Thai label)
_IMPERATIVE_HAI = r"(?:^|(?<=[\s(]))ให้(?!ได้)"
MODAL_CLASSES = [
    ("neg", r"\b(?:not|never|none|nothing|nobody|neither|nor|without|cannot|unable)\b(?!-)"
            r"|\bno\b(?![-.]?\s*\d)(?!-)|n't\b",
     r"ไม่|ห้าม|อย่า|ไร้|ปราศจาก|มิได้|มิใช่|เลิก|งด|ขาด|เปล่า", None, "warn", "ไม่/ห้าม/อย่า"),
    ("must", r"\b(?:must(?:n't)?|shall|mandatory|required|requires?|need(?:s|ed)? to|have to|has to|had to)\b",
     r"ต้อง|จำเป็น|บังคับ|ห้าม|อย่า|ขาดไม่ได้", _IMPERATIVE_HAI, "warn", "ต้อง/จำเป็น/ห้าม"),
    ("should", r"\b(?:should(?:n't)?|ought to|recommended|recommends?|advisable)\b",
     r"ควร|แนะนำ|น่าจะ|ดีกว่า|ดีที่สุด|อยากให้|ขอให้", _IMPERATIVE_HAI, "warn", "ควร/แนะนำ"),
    ("might", r"\b(?:might|possibly|perhaps|probably|maybe|likely|unlikely)\b",
     r"อาจ|น่าจะ|คงจะ|บางที|เป็นไปได้|มีโอกาส|มีแนวโน้ม|ไม่น่า", None, "warn", "อาจ/น่าจะ"),
    ("may", r"(?<!\d[ \t])\b[Mm]ay\b(?![ \t]*\d)",
     r"อาจ|ได้|น่าจะ|เป็นไปได้|มีโอกาส|อนุญาต", None, "warn", "อาจ (เป็นไปได้) หรือ ได้ (อนุญาต)"),
    ("could", r"\bcould(?:n't)?\b", r"อาจ|ได้|น่าจะ|เป็นไปได้|สามารถ", None, "info", "อาจ/ได้"),
    ("can", r"\b(?:can|cannot|can't|able to|unable)\b", r"ได้|สามารถ|เป็นไปได้", None, "info", "ได้/สามารถ"),
    ("will", r"\b(?:will|going to)\b|'ll\b",
     r"จะ|เดี๋ยว|ต่อไป|ภายหลัง|ต่อจากนี้|ในอนาคต|กำลัง|ไว้", None, "info", "จะ (ถ้ามีคำบอกเวลาแล้วข้ามได้)"),
]
_MODAL_RX = [(cid, _LazyRe(en, re.I if cid != "may" else 0), _LazyRe(th),
              _LazyRe(weak, re.M) if weak else None, sev, label)
             for cid, en, th, weak, sev, label in MODAL_CLASSES]


_SENT_END_RX = _LazyRe(r"[.!?;](?=\s)|\n|•")


def _sentence_at(text: str, pos: int, width: int = 70) -> str:
    """The sentence around pos, cut to about `width` characters."""
    a = 0
    for m in _SENT_END_RX.finditer(text, 0, pos):
        a = m.end()
    m = _SENT_END_RX.search(text, pos)
    b = m.start() + (1 if m and m.group(0) in ".!?;" else 0) if m else len(text)
    s = re.sub(r"\s+", " ", text[a:b]).strip()
    if len(s) > width:
        rel = max(0, pos - a - width // 3)
        s = ("…" if rel else "") + s[rel:rel + width].strip() + "…"
    return s


# English that carries no negation or modality a Thai rendering must keep: idioms ("don't
# hesitate"), requests ("Can you…?"), conditional inversion ("Should you need…"), and negative
# questions, which Thai answers by restating the verb (Isn't it deployed? → deploy แล้ว)
_EN_IDIOM_RX = _LazyRe(r"\b(?:do not|don't) hesitate\b|\bno (?:problem|worries|doubt)\b|\bnot only\b"
                          r"|\bnever mind\b|\bcan(?:'t|not) wait\b|\bnothing but\b", re.I)
_EN_NEG_QUESTION_RX = _LazyRe(r"(?:^|(?<=[.!?—\n]\s)|(?<=[.!?—]))\s*(?:Is|Are|Was|Were|Do|Does|Did|Wo|Ca|Could|"
                                 r"Should|Would|Have|Has|Had)n't\b[^.!?\n]*\?")
_EN_SKIP = {
    "can": _LazyRe(r"\b(?:can|could)\s+(?:you|we|I|u)\b", re.I),
    "could": _LazyRe(r"\bcould\s+(?:you|we|I|u)\b", re.I),
    "should": _LazyRe(r"(?:^|(?<=[.!?]\s))Should\s+(?:you|we|they|there|anyone|it)\b"),
}


def english_modals(text: str) -> list:
    """(class id, word, pos) for the first hit of each modality/negation class."""
    out = []
    base = _EN_NEG_QUESTION_RX.sub(_blank, _EN_IDIOM_RX.sub(_blank, text))
    for cid, en_rx, _, _, _, _ in _MODAL_RX:
        t = base
        skip = _EN_SKIP.get(cid)
        if skip:
            t = skip.sub(_blank, t)
        m = en_rx.search(t)
        if m:
            out.append((cid, m.group(0), m.start()))
    return out


# the weak marker (imperative ให้) stands in for must/should unless the translation shows a
# downgrade: more ควร than the source has should-words (must → ควร), more อาจ than might/may/could
_DOWNGRADE = {"must": ("should", _LazyRe(r"ควร")), "should": ("might", _LazyRe(r"อาจ"))}


def thai_has(cid: str, text: str, src: str = None) -> bool:
    for c, _, th_rx, weak_rx, _, _ in _MODAL_RX:
        if c != cid:
            continue
        if th_rx.search(text):
            return True
        if not (weak_rx and weak_rx.search(text)):
            return False
        if src is not None and cid in _DOWNGRADE:
            lower, th_lower = _DOWNGRADE[cid]
            n_src = sum(len(rx.findall(src)) for k, rx, _, _, _, _ in _MODAL_RX
                        if k in (lower, "may", "could") and (lower == "might" or k == lower))
            if len(th_lower.findall(text)) > n_src:
                return False
        return True
    return True


def _modal_meta(cid: str):
    for c, _, _, _, sev, label in _MODAL_RX:
        if c == cid:
            return sev, label
    return "info", ""


# --------------------------------------------------------------------------- glossary

def _english_forms(row: dict) -> list:
    forms = []
    for name in [row["term"]] + tn._split_multi(row.get("aliases", "")):
        name = re.sub(r"\s*\([^)]*\)\s*$", "", name).strip()
        if name and not tn.THAI_RE.search(name):
            forms.append(name)
    return forms


def _thai_forms(row: dict) -> dict:
    out = {}
    for cls, fields in (("T", ("translit",)), ("H", ("th", "th_official"))):
        vals = []
        for f in fields:
            v = (row.get(f) or "").strip()
            if v and tn.THAI_RE.search(v) and len(v) >= 3 and v not in vals:
                vals.append(v)
        if vals:
            out[cls] = vals
    return out


def _en_rx(forms: list):
    if not forms:
        return None
    alts = sorted(set(forms), key=len, reverse=True)
    return re.compile(r"(?<![A-Za-z0-9_\-])(" + "|".join(re.escape(a) for a in alts) + r")(?![A-Za-z0-9_])", re.I)


_PAREN_RX = _LazyRe(r"\([^()\n]*\)")
_FORM_CACHE = {"rows": None, "len": -1, "data": None}


def _form_index(rows: list):
    """Every glossary form → rows, cached for the glossary list in use."""
    if _FORM_CACHE["rows"] is rows and _FORM_CACHE["len"] == len(rows):
        return _FORM_CACHE["data"]
    thai = {}
    for i, row in enumerate(rows):
        for cls, vals in _thai_forms(row).items():
            for v in vals:
                thai.setdefault(v, []).append((i, cls))
    names = {}
    for row in rows:
        for name in _english_forms(row):
            names.setdefault(name.lower(), row)
    rx = _en_rx(list(names)) if names else None
    index = {r["term"]: i for i, r in enumerate(rows)}
    _FORM_CACHE.update(rows=rows, len=len(rows), data=(thai, rx, names, index))
    return _FORM_CACHE["data"]


def term_occurrences(masked: str, rows: list, candidates: set) -> dict:
    """{row index: {"E"|"T"|"H": [(start, end, text)]}} for candidate rows. Spans are claimed
    longest-first across the whole glossary (เทสต์เคส belongs to "test case", not "test"), text in
    parentheses is a gloss and not counted, and an English form of an all-lowercase term counts
    only in lowercase or at the start of a line (App Store, Settings are names)."""
    thai, rx, names, index = _form_index(rows)
    spans = []
    if rx:
        for m in rx.finditer(masked):
            row = names.get(m.group(1).lower())
            if row is None:
                continue
            i = index.get(row["term"])
            if i is None:
                continue
            word = m.group(1)
            if row["term"] == row["term"].lower() and word != word.lower():
                line_start = masked.rfind("\n", 0, m.start()) + 1
                if masked[line_start:m.start()].strip(" \t-*•>#") != "":
                    continue
            spans.append((m.start(), m.end(), [(i, "E")], word))
    for form, owners in thai.items():
        start = masked.find(form)
        while start != -1:
            spans.append((start, start + len(form), owners, form))
            start = masked.find(form, start + 1)
    parens = [(m.start(), m.end()) for m in _PAREN_RX.finditer(masked)]
    spans.sort(key=lambda s: (-(s[1] - s[0]), s[0]))
    taken = []
    out = {}
    for a, b, owners, text in spans:
        if any(a < y and x < b for x, y in taken):
            continue
        taken.append((a, b))
        if any(x < a and b < y for x, y in parens):
            continue
        mine = [(i, cls) for i, cls in owners if i in candidates]
        if len({i for i, _ in mine}) != 1:
            continue  # not a term we track, or a Thai form shared by two tracked terms
        i, cls = mine[0]
        out.setdefault(i, {}).setdefault(cls, []).append((a, b, text))
    return out


def term_consistency(text: str, masked: str, rows: list, candidates: set) -> list:
    issues = []
    occ = term_occurrences(masked, rows, candidates)
    for i, classes in sorted(occ.items()):
        row = rows[i]
        if "E" in classes and "T" in classes:
            sev, pair = "warn", ("E", "T")
        elif ("E" in classes or "T" in classes) and "H" in classes:
            sev, pair = "info", ("E" if "E" in classes else "T", "H")
        else:
            continue
        a, b = classes[pair[0]], classes[pair[1]]
        minority = a if len(a) < len(b) else b
        first = minority[0]
        forms = "%s (%d) กับ %s (%d)" % (a[0][2], len(a), b[0][2], len(b))
        issues.append(Issue("TM06", sev, "ศัพท์เดียวกันเขียนสองแบบ: %s" % forms,
                            tn._excerpt(text, first[0], first[1]), line=tn._line_of(text, first[0]),
                            fix="ใช้รูปเดียวทั้งชิ้น ตามนโยบายศัพท์", category="terminology",
                            key=("TM06", row["term"])))
    return issues


def _present(masked: str, forms: list, rx=None) -> list:
    hits = []
    if rx is not None:
        hits += [m.group(0) for m in rx.finditer(masked)]
    for f in forms:
        if f and f in masked:
            hits.append(f)
    return hits


def term_policy(src_masked: str, text: str, masked: str, rows: list, register: str, cfg: dict) -> tuple:
    """TM05: glossary terms of the source written in the translation in a form their policy does
    not accept (a Thai word for a keep_en term, English for a translate term), or in an `avoid`
    form. A term absent in every form is not reported: paraphrase for non-technical readers and
    a dropped term look the same to a glossary. Returns (issues, candidate row indexes)."""
    issues = []
    found = tn.find_terms(src_masked, rows, include_thai=False)
    _, _, _, index = _form_index(rows)
    candidates = {index[r["term"]] for r in found if r["term"] in index}
    mismatch = []
    unglossed = _PAREN_RX.sub(lambda m: " " * len(m.group(0)), masked)
    for row in found:
        policy, rendering = tn.resolve_term(row, register, cfg)
        en_forms = _english_forms(row)
        rx = _en_rx(en_forms)
        th = _thai_forms(row)
        has_en = bool(rx and rx.search(unglossed))
        has_tr = bool(_present(masked, th.get("T", [])))
        has_th = bool(_present(masked, th.get("H", [])))
        gloss = False
        if rx is not None:
            for m in _PAREN_RX.finditer(masked):
                if rx.search(m.group(0)) and re.search("[" + TH + r"][ \t]?$", masked[max(0, m.start() - 3):m.start()]):
                    gloss = True
                    break
        if policy in ("keep_en", "translit"):
            ok = True  # a Thai word for a keep-English term (ทดสอบ, อนุมัติ) is a style choice; calques are `avoid`
        elif policy == "th_en":
            ok = has_th or gloss
        else:
            ok = has_th
        seen = [label for label, flag in (("อังกฤษ", has_en), ("ทับศัพท์", has_tr), ("คำไทย", has_th)) if flag]
        if not ok and seen:
            mismatch.append("%s→%s [พบ%s]" % (row["term"], rendering, "/".join(seen)))
        # avoid forms: wrong renderings written for a term the source really contains
        good = [f for f in [rendering, row.get("th", ""), row.get("translit", ""), row.get("th_official", "")] if f]
        for bad in tn._avoid_entries(row, register):
            if len(bad) < 3 or not tn.THAI_RE.search(bad) or any(bad in g for g in good):
                continue
            pos = masked.find(bad)
            if pos == -1:
                continue
            sev = "warn" if (tn._avoid_is_misspelling(bad, row) or tn.thai_chars(bad) >= 5) else "info"
            issues.append(Issue("TM05", sev, "%s: ใช้ \"%s\" แทน \"%s\"" % (row["term"], rendering, bad),
                                tn._excerpt(text, pos, pos + len(bad)), line=tn._line_of(text, pos),
                                category="terminology", key=("TM05", "avoid", row["term"], bad),
                                fix="ตามนโยบายศัพท์ (thai_native.py terms)"))
    if mismatch:
        issues.append(Issue("TM05", "info", "ศัพท์เขียนต่างจากนโยบาย (%s): %s" % (register, " · ".join(mismatch[:6])),
                            category="terminology", key=("TM05", "mismatch") + tuple(sorted(mismatch)),
                            fix="ถ้าผู้อ่านไม่ใช่สายเทค อธิบายเป็นคำง่ายได้ ไม่ต้องตามนโยบาย"))
    return issues, candidates


# --------------------------------------------------------------------------- check-source

def _letters_en(masked: str) -> int:
    return len(re.findall(r"[A-Za-z0-9]", masked))


def _letters_th(masked: str) -> int:
    return tn.thai_chars(masked) + len(re.findall(r"[A-Za-z0-9]", masked))


# (Thai + Latin letters of the translation) / (letters of an English source) outside this band →
# AC05 info. Bench translations 2026-10-23 + terms-2026-10-23 (18 outputs, 3 arms): median 1.0,
# range 0.81–2.16; the two above 1.8 added explanations the source did not have
LENGTH_BAND = (0.5, 1.8)


def check_source(source: str, target: str, cfg: dict, register: str, glossary=None,
                 keep_notes: bool = False, doc_level: bool = False) -> tuple:
    """Return (issues, stats) comparing a translation with its source."""
    glossary = tn.load_glossary() if glossary is None else glossary
    issues = []
    src_blocks_all = split_blocks(source)
    tgt_blocks_all = split_blocks(target)
    tgt_blocks, notes = (tgt_blocks_all, []) if keep_notes else strip_notes(tgt_blocks_all, source)
    if notes:
        target_eff = _blank_outside(target, tgt_blocks)
        issues.append(Issue("AC00", "info", "ข้ามหมายเหตุท้ายข้อความ %d ย่อหน้า (L%d–%d) ไม่นำมาเทียบ"
                            % (len(notes), notes[0].line, notes[-1].end_line),
                            line=notes[0].line, fix="ไฟล์หรือข้อความที่ส่งต่อไม่ควรมีหมายเหตุถึงผู้สั่งงาน",
                            key=("AC00",)))
    else:
        target_eff = target
    src_masked = tn.mask_non_prose(source)
    tgt_masked = tn.mask_non_prose(target_eff)

    # AC01 numbers
    src_nums = extract_numbers(src_masked)
    tgt_nums = extract_numbers(tgt_masked)
    # a number the translation puts in backticks (`429`) is still there
    tgt_with_code = tn.mask_non_prose(_INLINE_RX.sub(lambda m: " " + m.group(1) + " ", target_eff))
    missing, _ = match_numbers(src_nums, extract_numbers(tgt_with_code))
    _, extra = match_numbers(src_nums, tgt_nums)
    th_words = _thai_word_values(tgt_masked)
    missing = [n for n in missing if not (_num_values(n) & th_words)]
    en_words = set()
    for m in _EN_NUMBER_WORD_RX.finditer(src_masked):
        en_words.add(float(_EN_NUMBER_WORDS[m.group(1).lower()]))
    extra = [n for n in extra if not (_num_values(n) & en_words)]
    for n in missing:
        issues.append(Issue("AC01", "warn", "ตัวเลขในต้นฉบับไม่พบในฉบับแปล: %s" % n.display,
                            _sentence_at(src_masked, n.pos), src_line=tn._line_of(source, n.pos),
                            fix="คงตัวเลข หน่วย และวันที่ตามต้นฉบับ", key=("AC01", "missing", sorted(n.keys)[0]),
                            needle="num:" + "|".join(sorted(n.keys))))
    if extra:
        first = extra[0]
        issues.append(Issue("AC01", "info", "ตัวเลขที่ต้นฉบับไม่มี: %s" % ", ".join(n.display for n in extra[:5]),
                            tn._excerpt(target_eff, first.pos, first.pos + len(first.display)),
                            line=tn._line_of(target_eff, first.pos), fix="ไม่เติมตัวเลขที่ต้นฉบับไม่ได้ให้",
                            key=("AC01", "extra") + tuple(sorted(sorted(n.keys)[0] for n in extra))))

    # AC02 protected tokens
    sp, tp = protected_tokens(source), protected_tokens(target_eff)
    tgt_codes = Counter(c for c, _ in tp["code_block"])
    for code, pos in sp["code_block"]:
        if tgt_codes[code] > 0:
            tgt_codes[code] -= 1
            continue
        loose = [c for c in tgt_codes if tgt_codes[c] > 0 and _strip_comments(c) == _strip_comments(code)]
        if loose:
            tgt_codes[loose[0]] -= 1
            issues.append(Issue("AC02", "info", "code block ต่างจากต้นฉบับเฉพาะบรรทัด comment",
                                code.split("\n")[0][:60], src_line=tn._line_of(source, pos),
                                key=("AC02", "code_comment", code[:80]), fix="แปล comment ได้ แต่โค้ดต้องเหมือนเดิม"))
        else:
            issues.append(Issue("AC02", "error", "code block ไม่ตรงกับต้นฉบับ (แก้ หาย หรือแปลโค้ด)",
                                code.split("\n")[0][:60], src_line=tn._line_of(source, pos),
                                key=("AC02", "code", code[:80]), fix="คัดลอก code block จากต้นฉบับทุกตัวอักษร",
                                needle="code:" + code))
    tgt_inline = {c for c, _ in tp["inline"]}
    lost_inline = []
    for code, pos in sp["inline"]:
        if code in tgt_inline or code in [c for c, _ in lost_inline]:
            continue
        lost_inline.append((code, pos))
    plain = [c for c, _ in lost_inline if c in target_eff]
    gone = [(c, p) for c, p in lost_inline if c not in target_eff]
    if gone:
        issues.append(Issue("AC02", "warn", "inline code หาย: %s" % ", ".join("`%s`" % c for c, _ in gone[:5]),
                            _sentence_at(source, gone[0][1]), src_line=tn._line_of(source, gone[0][1]),
                            key=("AC02", "inline") + tuple(sorted(c for c, _ in gone)),
                            fix="คงชื่อใน backtick ตามต้นฉบับ", needle="`%s`" % gone[0][0]))
    if plain:
        issues.append(Issue("AC02", "info", "เอา backtick ออก: %s" % ", ".join("`%s`" % c for c in plain[:5]),
                            key=("AC02", "backtick") + tuple(sorted(plain))))
    for kind, label, sev, sev_extra in (("url", "URL", "error", "warn"), ("email", "อีเมล", "error", "warn"),
                                        ("placeholder", "placeholder", "error", "error"),
                                        ("tag", "แท็ก", "warn", "warn"), ("mention", "@ชื่อ", "warn", "info"),
                                        ("ticket", "ticket key", "warn", "info")):
        s_c = Counter(t for t, _ in sp[kind])
        t_c = Counter(t for t, _ in tp[kind])
        lost = list((s_c - t_c).elements())
        added = list((t_c - s_c).elements())
        if lost:
            pos = next(p for t, p in sp[kind] if t == lost[0])
            issues.append(Issue("AC02", sev, "%s ในต้นฉบับหายหรือถูกแก้: %s" % (label, ", ".join(lost[:5])),
                                _sentence_at(source, pos), src_line=tn._line_of(source, pos),
                                key=("AC02", kind, "lost") + tuple(sorted(lost)),
                                fix="คงไว้ตามต้นฉบับทุกตัวอักษร", needle=lost[0]))
        if added and kind in ("url", "email", "placeholder", "tag"):
            pos = next(p for t, p in tp[kind] if t == added[0])
            issues.append(Issue("AC02", sev_extra, "%s ที่ต้นฉบับไม่มี: %s" % (label, ", ".join(added[:5])),
                                tn._excerpt(target_eff, pos, pos + len(added[0])), line=tn._line_of(target_eff, pos),
                                key=("AC02", kind, "added") + tuple(sorted(added)), fix="ตัดออก ถ้าต้นฉบับไม่ได้ให้"))

    # AC03 markdown structure
    s_md, t_md = md_structure(source), md_structure(target_eff)
    names = {"heading": "หัวข้อ", "list": "รายการ (bullet)", "table_row": "แถวตาราง", "link": "ลิงก์",
             "image": "รูป"}
    for kind, label in names.items():
        a, b = s_md[kind], t_md[kind]
        if a == b:
            continue
        if kind in ("link", "image") or a > 0:
            sev = "warn"
        else:
            sev = "info"
        issues.append(Issue("AC03", sev, "%s: ต้นฉบับ %d ฉบับแปล %d" % (label, a, b),
                            key=("AC03", kind), fix="คงโครงเอกสาร (หัวข้อ รายการ ตาราง ลิงก์) ตามต้นฉบับ"
                            if sev == "warn" else "ต้นฉบับไม่มี ถ้าไม่จำเป็นคงรูปเดิม"))

    # AC04 negation and modality, by aligned paragraph when the paragraph counts match
    # prose paragraphs only: code-only blocks and rule lines are not translation units
    s_units = [b for b in src_blocks_all if _letters_en(tn.mask_non_prose(b.text))]
    t_units = [b for b in tgt_blocks if _letters_th(tn.mask_non_prose(b.text)) and not _HR_RX.match(b.text)]
    aligned = "document"
    if not doc_level and len(s_units) == len(t_units) > 1:
        ratios = []
        for sb, tb in zip(s_units, t_units):
            se = _letters_en(tn.mask_non_prose(sb.text))
            if se >= 40:  # headings and one-liners vary too much to tell a misalignment
                ratios.append(_letters_th(tn.mask_non_prose(tb.text)) * 1.0 / se)
        med = sorted(ratios)[len(ratios) // 2] if ratios else 1.0
        if all(0.33 <= r / (med or 1) <= 3 for r in ratios):
            aligned = "paragraph"
    if aligned == "paragraph":
        units = [(k, tn.mask_non_prose(s_units[k].text), s_units[k].line,
                  tgt_masked[t_units[k].start:t_units[k].end], t_units[k].line) for k in range(len(s_units))]
    else:
        units = [(None, src_masked, 0, tgt_masked, 0)]
    for k, s_text, s_line, t_text, t_line in units:
        for cid, word, pos in english_modals(s_text):
            if thai_has(cid, t_text, s_text):
                continue
            sev, label = _modal_meta(cid)
            where = ""
            if k is not None:
                near = [t_units[j] for j in (k - 1, k + 1) if 0 <= j < len(t_units)]
                if any(thai_has(cid, tgt_masked[b.start:b.end], s_text) for b in near):
                    sev = "info"
                    where = " (มีในย่อหน้าข้างเคียง)"
                where = " ¶%d%s" % (k + 1, where)
            msg = ("ต้นฉบับมีคำปฏิเสธ (%s) แต่ฉบับไทยไม่มี %s%s" if cid == "neg" else
                   "ต้นฉบับมี %s แต่ฉบับไทยไม่มี %s%s") % (word, label, where)
            issues.append(Issue("AC04", sev, msg, _sentence_at(s_text, pos),
                                line=t_line, src_line=(s_line or 1) + s_text.count("\n", 0, pos),
                                fix="เทียบประโยคนี้กับต้นฉบับ: น้ำหนัก ต้อง/ควร/อาจ และคำปฏิเสธต้องตรง",
                                key=("AC04", cid) + ((k,) if k is not None else ()), needle="modal:" + cid))

    # AC05 length ratio (Latin-script sources only)
    src_len = _letters_en(src_masked)
    other = len(re.findall(r"[^\W\d_A-Za-z]", src_masked))
    tgt_len = _letters_th(tgt_masked)
    ratio = (tgt_len * 1.0 / src_len) if src_len else 0.0
    if src_len >= 200 and other <= src_len * 0.3 and not (LENGTH_BAND[0] <= ratio <= LENGTH_BAND[1]):
        issues.append(Issue("AC05", "info", "ความยาวผิดปกติ: ฉบับแปลยาว %.2f เท่าของต้นฉบับ (ปกติ %.2f–%.2f)"
                            % (ratio, LENGTH_BAND[0], LENGTH_BAND[1]), key=("AC05",),
                            fix="สั้นไปอาจตกหล่น ยาวไปอาจเติมเนื้อหาที่ต้นฉบับไม่มี"))

    # TM05 glossary policy, TM06 consistency
    term_issues, candidates = term_policy(src_masked, target_eff, tgt_masked, glossary, register, cfg)
    issues += term_issues
    issues += term_consistency(target_eff, tgt_masked, glossary, candidates)

    issues.sort(key=lambda i: (SEVERITY_ORDER.get(i.severity, 3), i.line or 10 ** 6, i.src_line))
    stats = {
        "source_paragraphs": len(s_units), "target_paragraphs": len(t_units), "aligned": aligned,
        "notes_skipped": len(notes), "length_ratio": round(ratio, 2),
        "by_severity": {s: sum(1 for i in issues if i.severity == s) for s in SEVERITY_ORDER},
    }
    return issues, stats


def format_issues(issues: list, stats: dict, limit: int = 12) -> str:
    notes = [i for i in issues if i.rule == "AC00"]
    real = [i for i in issues if i.rule != "AC00"]
    if not real:
        out = ["thai-native check-source: ไม่พบปัญหา · ตัวเลข code ลิงก์ คำปฏิเสธ modality และศัพท์ตรงกับต้นฉบับ"]
    else:
        sev = Counter(i.severity for i in real)
        out = ["thai-native check-source: %d จุด (error %d, warn %d, info %d) · ต้นฉบับ %d ¶ · ฉบับแปล %d ¶ · เทียบ%s"
               % (len(real), sev["error"], sev["warn"], sev["info"], stats["source_paragraphs"],
                  stats["target_paragraphs"], "ราย¶" if stats["aligned"] == "paragraph" else "ทั้งเอกสาร")]
        out += [_fmt_issue(i) for i in real[:limit]]
        if len(real) > limit:
            out.append("… อีก %d จุด (--limit, --json)" % (len(real) - limit))
    out += [_fmt_issue(i) for i in notes]
    return "\n".join(out)


def _fmt_issue(i: Issue) -> str:
    line = "L%-4s %-5s %s %s" % (i.line or "-", i.severity, i.rule, i.message)
    if i.excerpt:
        line += "  «%s»" % i.excerpt
    if i.src_line:
        line += " (ต้นฉบับ L%d)" % i.src_line
    if i.fix and i.severity != "info":
        line += "  → " + i.fix
    return line


# --------------------------------------------------------------------------- compare

_TH_NEG_RX = _LazyRe(r"ไม่|ห้าม|อย่า|ไร้|ปราศจาก|มิได้|มิใช่|เลิก|งด")
_TH_MODAL = [("ต้อง/จำเป็น/ห้าม", _LazyRe(r"ต้อง|จำเป็น|ห้าม")), ("ควร/แนะนำ", _LazyRe(r"ควร|แนะนำ")),
             ("อาจ/น่าจะ", _LazyRe(r"อาจ|น่าจะ"))]


def _norm_ws(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def change_ratio(a: str, b: str) -> float:
    a, b = _norm_ws(a), _norm_ws(b)
    if a == b:
        return 0.0
    return 1.0 - difflib.SequenceMatcher(None, a, b, autojunk=False).ratio()


def align_blocks(a: list, b: list) -> list:
    """[(i, j)] with i or j None for a deleted/inserted paragraph: a similarity alignment (pairs need
    ratio ≥ 0.3) in which a deletion right next to an insertion is one rewritten paragraph. Equal
    counts pair by order unless the alignment scores clearly better."""
    n, m = len(a), len(b)
    an = [_norm_ws(x.text) for x in a]
    bn = [_norm_ws(x.text) for x in b]

    def sim(i, j):
        sm = difflib.SequenceMatcher(None, an[i], bn[j], autojunk=False)
        if sm.real_quick_ratio() < 0.3 or sm.quick_ratio() < 0.3:
            return 0.0
        r = sm.ratio()
        return r if r >= 0.3 else 0.0

    band = abs(n - m) + 3
    score = [[0.0] * (m + 1) for _ in range(n + 1)]
    move = [[None] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            best, mv = score[i - 1][j], "a"
            if score[i][j - 1] > best:
                best, mv = score[i][j - 1], "b"
            if abs((i - 1) * m - (j - 1) * n) <= band * max(n, m):
                s = 1.0 if an[i - 1] == bn[j - 1] else sim(i - 1, j - 1)
                if s and score[i - 1][j - 1] + s > best:
                    best, mv = score[i - 1][j - 1] + s, "ab"
            score[i][j], move[i][j] = best, mv
    pairs = []
    i, j = n, m
    while i > 0 or j > 0:
        mv = move[i][j] if i > 0 and j > 0 else ("a" if i > 0 else "b")
        if mv == "ab":
            pairs.append((i - 1, j - 1))
            i, j = i - 1, j - 1
        elif mv == "a":
            pairs.append((i - 1, None))
            i -= 1
        else:
            pairs.append((None, j - 1))
            j -= 1
    pairs.reverse()
    if n == m:  # keep the plain order unless the similarity alignment is clearly better
        order = sum(1.0 if an[k] == bn[k] else sim(k, k) for k in range(n))
        if score[n][m] <= order + 0.1:
            return [(k, k) for k in range(n)]
    merged = []
    for pair in pairs:
        if merged and merged[-1][1] is None and pair[0] is None and merged[-1][0] is not None:
            merged[-1] = (merged[-1][0], pair[1])
        elif merged and merged[-1][0] is None and pair[1] is None and merged[-1][1] is not None:
            merged[-1] = (pair[0], merged[-1][1])
        else:
            merged.append(pair)
    return merged


def _num_counter(text: str) -> tuple:
    nums = extract_numbers(tn.mask_non_prose(text))
    return Counter(sorted(n.keys)[0] for n in nums), {sorted(n.keys)[0]: n.display for n in nums}


def _protected_set(text: str) -> Counter:
    toks = protected_tokens(text)
    c = Counter()
    for kind in ("code_block", "inline", "url", "email", "placeholder", "mention", "ticket"):
        for t, _ in toks[kind]:
            c[(kind, t)] += 1
    return c


def drift(a: str, b: str, rows: list = None) -> tuple:
    """Meaning drift between two Thai versions of one paragraph: (hard reasons, soft reasons)."""
    hard, soft = [], []
    (na, da), (nb, db) = _num_counter(a), _num_counter(b)
    if na != nb:
        lost = ", ".join(da.get(k, k) for k in (na - nb).elements())
        added = ", ".join(db.get(k, k) for k in (nb - na).elements())
        hard.append("ตัวเลขเปลี่ยน%s%s" % ((" หาย: " + lost) if lost else "", (" เพิ่ม: " + added) if added else ""))
    pa, pb = _protected_set(a), _protected_set(b)
    if pa != pb:
        lost = [t for _, t in (pa - pb).elements()]
        hard.append("code/ลิงก์/ชื่อเปลี่ยน%s" % ((": " + ", ".join(lost[:3])) if lost else ""))
    ma, mb = tn.mask_non_prose(a), tn.mask_non_prose(b)
    ca, cb = len(_TH_NEG_RX.findall(ma)), len(_TH_NEG_RX.findall(mb))
    if ca != cb:
        soft.append("คำปฏิเสธเปลี่ยน (%d → %d)" % (ca, cb))
    for label, rx in _TH_MODAL:
        if rx.search(ma) and not rx.search(mb):
            soft.append("%s หาย" % label)
    if rows:
        _, _, _, index = _form_index(rows)
        found = tn.find_terms(ma, rows)
        cand = {index[r["term"]] for r in found if r["term"] in index}
        occ_a = term_occurrences(ma, rows, cand)
        occ_b = term_occurrences(mb, rows, cand)
        lost_terms = [rows[i]["term"] for i in occ_a if i not in occ_b]
        if lost_terms:
            soft.append("ศัพท์หาย: %s" % ", ".join(lost_terms[:3]))
    return hard, soft


def _block_of(blocks: list, line: int):
    for k, b in enumerate(blocks):
        if b.line <= line <= b.end_line:
            return k
    return None


def compare_texts(draft: str, revised: str, cfg: dict, register: str, genre: str = "", source=None,
                  max_change: float = 0.35, glossary=None) -> dict:
    glossary = tn.load_glossary() if glossary is None else glossary
    rules = tn.load_patterns()
    # document-level findings (density thresholds, particle density) cannot be placed in one paragraph
    aggregate = {r.get("id") for r in rules if r.get("max_per_1k") is not None or r.get("min_count", 1) > 1
                 or r.get("type") == "builtin:particle_density"}
    a_blocks, b_blocks = split_blocks(draft), split_blocks(revised)
    pairs = align_blocks(a_blocks, b_blocks)
    fa, sa = tn.lint_text(draft, cfg, register, genre, rules=rules, glossary=glossary)
    fb, sb = tn.lint_text(revised, cfg, register, genre, rules=rules, glossary=glossary)

    def per_block(findings, blocks):
        counts = [0] * len(blocks)
        for f in findings:
            if f.severity in ("error", "warn") and f.rule not in aggregate:
                k = _block_of(blocks, f.line)
                if k is not None:
                    counts[k] += 1
        return counts

    lint_a, lint_b = per_block(fa, a_blocks), per_block(fb, b_blocks)
    src_a = [0] * len(a_blocks)
    new_src_by_b = {}
    doc_src = []
    src_before = src_after = None
    if source is not None:
        ia, _ = check_source(source, draft, cfg, register, glossary, doc_level=True)
        ib, _ = check_source(source, revised, cfg, register, glossary, doc_level=True)
        ia = [i for i in ia if i.rule not in ("AC00", "AC05")]
        ib = [i for i in ib if i.rule not in ("AC00", "AC05")]
        src_before, src_after = len(ia), len(ib)
        for i in ia:
            k = _block_of(a_blocks, i.line) if i.line else None
            if k is not None:
                src_a[k] += 1
        keys_a = {tuple(i.key) for i in ia}
        a_to_b = {i: j for i, j in pairs if i is not None and j is not None}
        for issue in ib:
            if tuple(issue.key) in keys_a or issue.severity == "info":
                continue
            target = None
            if issue.needle.startswith("modal:"):
                cid = issue.needle.split(":", 1)[1]
                for i, j in pairs:
                    if i is not None and j is not None and \
                            thai_has(cid, tn.mask_non_prose(a_blocks[i].text)) and \
                            not thai_has(cid, tn.mask_non_prose(b_blocks[j].text)):
                        target = j
                        break
            elif issue.needle.startswith("code:"):
                code = issue.needle[5:]
                for i, j in pairs:
                    if i is not None and j is not None and \
                            code in [c for c, _ in protected_tokens(a_blocks[i].text)["code_block"]] and \
                            code not in [c for c, _ in protected_tokens(b_blocks[j].text)["code_block"]]:
                        target = j
                        break
            elif issue.needle.startswith("num:"):
                keys = set(issue.needle[4:].split("|"))
                for i, j in pairs:
                    if i is not None and j is not None and \
                            any(n.keys & keys for n in extract_numbers(tn.mask_non_prose(a_blocks[i].text))) and \
                            not any(n.keys & keys for n in extract_numbers(tn.mask_non_prose(b_blocks[j].text))):
                        target = j
                        break
            elif issue.needle:
                for i, b in enumerate(a_blocks):
                    if issue.needle in b.text.translate(THAI_DIGITS) and i in a_to_b and \
                            issue.needle not in b_blocks[a_to_b[i]].text.translate(THAI_DIGITS):
                        target = a_to_b[i]
                        break
            if target is None and issue.line:
                target = _block_of(b_blocks, issue.line)
            if target is None:
                doc_src.append(issue)
            else:
                new_src_by_b.setdefault(target, []).append(issue)

    paras = []
    for n, (i, j) in enumerate(pairs):
        a = a_blocks[i] if i is not None else None
        b = b_blocks[j] if j is not None else None
        entry = {"n": n + 1, "draft_lines": [a.line, a.end_line] if a else None,
                 "revised_lines": [b.line, b.end_line] if b else None,
                 "excerpt": _norm_ws((b or a).text)[:40]}
        if a is None or b is None:
            entry.update(verdict="review", change=1.0, reasons=["เพิ่มย่อหน้าใหม่" if a is None else "ลบย่อหน้า"],
                         lint=[lint_a[i] if a else 0, lint_b[j] if b else 0])
            paras.append(entry)
            continue
        ch = change_ratio(a.text, b.text)
        la, lb = lint_a[i], lint_b[j]
        entry.update(change=round(ch, 3), lint=[la, lb])
        if source is not None:
            entry["source_new"] = [x.message for x in new_src_by_b.get(j, [])]
        if ch == 0:
            entry.update(verdict="same", reasons=[])
            paras.append(entry)
            continue
        hard, soft = drift(a.text, b.text, glossary)
        revert, review = list(hard), list(soft)
        if lb > la:
            revert.append("lint เพิ่ม (%d → %d)" % (la, lb))
        if new_src_by_b.get(j):
            rules_hit = sorted({x.rule for x in new_src_by_b[j]})
            revert.append("ต้นฉบับ +%d (%s)" % (len(new_src_by_b[j]), ", ".join(rules_hit)))
        flagged = la > 0 or src_a[i] > 0
        if not flagged and ch > max_change:
            revert.append("ไม่มีจุดที่ flag แต่แก้ %d%% (เกณฑ์ %d%%)" % (round(ch * 100), round(max_change * 100)))
        elif flagged and ch > max_change and lb >= la:
            review.append("แก้ %d%% แต่จุดที่ flag ไม่ลด" % round(ch * 100))
        elif flagged and ch > 0.6:
            review.append("เขียนใหม่ %d%% เช็กความหมายกับร่างแรก" % round(ch * 100))
        verdict = "revert" if revert else ("review" if review else "keep")
        entry.update(verdict=verdict, reasons=revert or review)
        paras.append(entry)
    changed = [p for p in paras if p["verdict"] != "same"]
    return {
        "paragraphs": paras,
        "summary": {
            "paragraphs": len(pairs), "changed": len(changed),
            "keep": sum(1 for p in paras if p["verdict"] == "keep"),
            "revert": [p["n"] for p in paras if p["verdict"] == "revert"],
            "review": [p["n"] for p in paras if p["verdict"] == "review"],
            "lint_score": [sa["weighted_per_1k"], sb["weighted_per_1k"]],
            "source_issues": [src_before, src_after] if source is not None else None,
            "source_unplaced": [x.message for x in doc_src],
            "change": round(change_ratio(draft, revised), 3),
        },
        "_pairs": pairs, "_blocks": (a_blocks, b_blocks),
    }


def merge_reverted(revised: str, result: dict) -> str:
    """The revision with every `revert` paragraph replaced by its draft version."""
    a_blocks, b_blocks = result["_blocks"]
    verdict = {p["n"]: p["verdict"] for p in result["paragraphs"]}
    repl = []
    for n, (i, j) in enumerate(result["_pairs"]):
        if verdict.get(n + 1) == "revert" and i is not None and j is not None:
            repl.append((b_blocks[j].start, b_blocks[j].end, a_blocks[i].text))
    out = revised
    for start, end, text in sorted(repl, reverse=True):
        out = out[:start] + text + out[end:]
    return out


def format_compare(result: dict) -> str:
    s = result["summary"]
    head = "thai-native compare: %d ¶ · แก้ %d ¶ (keep %d · revert %d · review %d) · lint %.1f → %.1f/1k · แก้รวม %d%%" % (
        s["paragraphs"], s["changed"], s["keep"], len(s["revert"]), len(s["review"]),
        s["lint_score"][0], s["lint_score"][1], round(s["change"] * 100))
    if s["source_issues"] is not None:
        head += " · ต้นฉบับ %d → %d จุด" % tuple(s["source_issues"])
    out = [head]
    for p in result["paragraphs"]:
        if p["verdict"] == "same":
            continue
        lines = p["revised_lines"] or p["draft_lines"]
        loc = "L%d" % lines[0] + ("-%d" % lines[1] if lines[1] != lines[0] else "")
        out.append("¶%-3d %-8s %-6s แก้ %3d%%  lint %d→%d  %s  «%s»" % (
            p["n"], loc, p["verdict"], round(p["change"] * 100), p["lint"][0], p["lint"][1],
            "; ".join(p["reasons"][:3]) or "-", p["excerpt"]))
    for msg in s["source_unplaced"][:3]:
        out.append("ต้นฉบับ (ทั้งเอกสาร): " + msg)
    tail = []
    if s["revert"]:
        tail.append("REVERT " + ", ".join("¶%d" % n for n in s["revert"]) + " → คืนข้อความจากร่างแรก (--merged FILE ทำให้)")
    if s["review"] or s["source_unplaced"]:
        tail.append("REVIEW " + (", ".join("¶%d" % n for n in s["review"]) or "ทั้งเอกสาร") + " → เทียบความหมายกับร่างแรก")
    if not tail:
        tail.append("ACCEPT ใช้ฉบับแก้ได้")
    out.append("ผล: " + " · ".join(tail) + " · รอบเดียวจบ ไม่ต้องแก้ซ้ำ")
    return "\n".join(out)


# --------------------------------------------------------------------------- snapshots

def snapshot_dir() -> Path:
    data = tn._clean_path_arg(os.environ.get("CLAUDE_PLUGIN_DATA"))
    if data:
        return Path(data) / "snapshots"
    xdg = os.environ.get("XDG_CACHE_HOME")
    base = Path(xdg).expanduser() if xdg else Path.home() / ".cache"
    return base / "thai-native" / "snapshots"


def snapshot_path(file: str) -> Path:
    digest = hashlib.sha1(str(Path(file).resolve()).encode("utf-8")).hexdigest()[:16]
    return snapshot_dir() / (digest + ".txt")


# --------------------------------------------------------------------------- cli

def _read_arg(path, text):
    if text is not None:
        return text
    if path:
        if path == "-":
            return sys.stdin.read()
        return Path(path).read_text(encoding="utf-8")
    return None


def _register_for(args) -> tuple:
    cfg, _, _ = tn.load_config(tn._cli_cfg(args))
    return cfg, tn._effective_register(cfg, getattr(args, "genre", "") or "")


def cmd_check_source(args) -> int:
    source = _read_arg(args.source, args.source_text)
    target = _read_arg(args.target, args.target_text)
    if target is None and not sys.stdin.isatty():
        target = sys.stdin.read()
    if not source or not source.strip() or not target or not target.strip():
        print("usage: thai_native.py check-source (--source FILE | --source-text T) "
              "(--target FILE | --target-text T | stdin) [--register R] [--json]", file=sys.stderr)
        return 2
    cfg, register = _register_for(args)
    issues, stats = check_source(source, target, cfg, register, keep_notes=args.keep_notes)
    if args.json:
        print(json.dumps({"register": register, "stats": stats, "findings": [i.as_dict() for i in issues]},
                         ensure_ascii=False, indent=1))
    else:
        print(format_issues(issues, stats, limit=args.limit))
    if args.strict and any(i.severity in ("error", "warn") for i in issues):
        return 1
    return 0


def cmd_compare(args) -> int:
    if args.snapshot:
        dest = snapshot_path(args.snapshot)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(Path(args.snapshot).read_text(encoding="utf-8"), encoding="utf-8")
        print("thai-native compare: เก็บร่างแรกไว้แล้ว (%s) · หลังแก้รัน compare --revised %s" % (dest, args.snapshot))
        return 0
    revised = _read_arg(args.revised, args.revised_text)
    draft = _read_arg(args.draft, args.draft_text)
    if draft is None and args.revised:
        snap = snapshot_path(args.revised)
        if snap.is_file():
            draft = snap.read_text(encoding="utf-8")
    if draft is None or revised is None:
        print("usage: thai_native.py compare --draft A --revised B [--source SRC] [--merged OUT] "
              "(or compare --snapshot FILE before editing, then compare --revised FILE)", file=sys.stderr)
        return 2
    source = _read_arg(args.source, args.source_text)
    cfg, register = _register_for(args)
    result = compare_texts(draft, revised, cfg, register, args.genre or "", source=source,
                           max_change=args.max_change)
    if args.merged:
        merged = merge_reverted(revised, result)
        if args.merged == "-":
            sys.stdout.write(merged)
            return 0
        crlf = False  # keep the file's line endings (read_text turned CRLF into LF)
        if args.revised and os.path.isfile(args.revised):
            with open(args.revised, encoding="utf-8", newline="") as fh:
                crlf = "\r\n" in fh.read()
        with open(args.merged, "w", encoding="utf-8", newline="") as fh:
            fh.write(merged.replace("\n", "\r\n") if crlf else merged)
    if args.json:
        public = {k: v for k, v in result.items() if not k.startswith("_")}
        print(json.dumps(dict(public, register=register), ensure_ascii=False, indent=1))
    else:
        print(format_compare(result))
        if args.merged:
            print("เขียนฉบับที่คืน ¶ revert แล้วไว้ที่ %s" % args.merged)
    return 0


def setup_check_source(p) -> None:
    tn._add_common(p, text=False)
    p.add_argument("--source", "-s", help="source file (English or other language)")
    p.add_argument("--source-text", dest="source_text")
    p.add_argument("--target", "-t", help="Thai translation file (default: stdin)")
    p.add_argument("--target-text", dest="target_text")
    p.add_argument("--genre", default="")
    p.add_argument("--json", action="store_true")
    p.add_argument("--strict", action="store_true", help="exit 1 if error/warn found")
    p.add_argument("--keep-notes", dest="keep_notes", action="store_true",
                   help="compare trailing translator notes too")
    p.add_argument("--limit", type=int, default=12)
    p.set_defaults(func=cmd_check_source)


def setup_compare(p) -> None:
    tn._add_common(p, text=False)
    p.add_argument("--draft", "-a", help="first draft (default: the --snapshot of --revised)")
    p.add_argument("--draft-text", dest="draft_text")
    p.add_argument("--revised", "-b", help="revised version")
    p.add_argument("--revised-text", dest="revised_text")
    p.add_argument("--source", "-s", help="translation source: also compare check-source findings")
    p.add_argument("--source-text", dest="source_text")
    p.add_argument("--snapshot", metavar="FILE", help="save FILE as the draft before editing it")
    p.add_argument("--merged", metavar="OUT", help="write the revision with revert paragraphs restored")
    p.add_argument("--max-change", dest="max_change", type=float, default=0.35,
                   help="revert an unflagged paragraph changed more than this (default 0.35)")
    p.add_argument("--genre", default="")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_compare)
