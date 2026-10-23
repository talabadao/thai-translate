#!/usr/bin/env python3
"""thai-learn: learn from the edits a user makes to Thai drafts the AI wrote (local only).

Standard library only (Python 3.8+); no network code in this module (a unit test checks it).
Design: docs/research/10-evaluation-learning-loops.md §4 and §7b. This is the v0.2 core:
capture → mine → the user approves each proposal → personal overlays. Nothing is applied on
its own, and nothing is sent anywhere.

Run through the main CLI:  thai_native.py learn [--data-dir DIR] ACTION
  status            is learning on, what is stored, how much space it takes
  add               store a (draft, final) pair: --draft F --final F | --draft-text/--final-text |
                    stdin (JSON {"draft","final","genre","register"}, or draft, a line <<<FINAL>>>, final)
  scan              compare every snapshot with the file on disk; a user edit becomes a pair
  mine [--json]     proposals from the stored pairs (writes nothing)
  apply ID…         write accepted proposals to the personal overlays
  reject ID…        never propose these again
  stats [--json]    edit rate per genre and week, acceptance rate of each lint rule
  forget            delete the learn data dir (accepted rules stay in your config)

Data: <data dir>/learn/ where data dir = --data-dir, else $CLAUDE_PLUGIN_DATA (set for hooks;
skills pass it as --data-dir, the Bash tool does not have it), else the user config dir.
  snapshots/<sha1(path)>.json   last text Claude wrote to a file (kept 30 days)
  pairs.jsonl                   draft/final pairs (kept 60 days)
  decisions.json                proposal ids the user accepted or rejected
Old entries are pruned on every write. Passive capture needs config `learn on`, and only the
user's own settings count (env, plugin option, user config): a repo's .thai-native/config.json
cannot switch it on for everyone who clones it.

Finding edits: both texts go through thai_native.mask_non_prose() (code, URLs, front matter and
❌ examples are blanked with offsets kept). difflib compares lines first, then whitespace-separated
chunks inside changed lines, then units inside changed chunks (common prefix and suffix are
trimmed at each level, so long files and one-line paragraphs stay fast). Units are English words,
numbers, whitespace runs, single punctuation marks, and Thai character clusters approximated by
    [เ-ไ]?[ก-ฮ][ ั ิ-ฺ ็-๎]*[ะาำๅ]?
(a consonant with its leading vowel, above/below vowels, tone marks and a following ะ/า/ำ). This
is not the full 42-rule TCC, but it never splits a mark from its consonant, which is all a diff
needs. Edits separated by at most 2 Thai clusters are merged (ดำเนินการแก้ไข → แก้ is one edit).
The edit itself is the key; it is not widened to the next space, because Thai runs have no spaces
and a widened key would never recur across documents. Word fragments that a cluster diff can
produce are filtered by the statistics below (a fragment appears in many drafts it was not
edited in) and, finally, by the user, who approves every proposal.

Classes (§7b): punctuation/whitespace only (evidence only) · particle/pronoun (ครับ ↔ ค่ะ swap →
config `particle`; other particle or pronoun changes → note) · term (a glossary term, alias or
Thai form on either side → register-scoped personal term override) · deleted phrase (≥ 4 Thai
letters → local lint rule, severity info) · replacement (both sides ≤ 20 chars → local lint rule
with a fix) · rewrite (> 60 chars, ignored in v0.2). Pairs edited more than 60% are not mined.

Proposal rule (§4.3): edited in ≥ 3 documents on ≥ 2 days, and the Wilson lower bound (z = 1.645)
of edited documents / documents whose AI draft contained `before` is ≥ 0.5. `before` is counted
in every stored draft, including drafts the user left as they were.
"""

from __future__ import annotations

import argparse
import datetime
import difflib
import hashlib
import json
import math
import os
import re
import shutil
import statistics
import sys
import time
from pathlib import Path

import thai_native as tn

SNAPSHOT_TTL_DAYS = 30
PAIR_TTL_DAYS = 60
MIN_THAI_CHARS = 50            # passive capture ignores files with fewer Thai letters
MAX_FILE_BYTES = 512 * 1024    # and larger files (the hook has a 15 s budget)
MAX_TEXT_CHARS = 200000
MAX_PAIRS = 1000
MIN_DOCS = 3
MIN_DAYS = 2
MIN_LOWER = 0.5
Z = 1.645
MAX_LOCAL_RULES = 40           # §4.4: personal rules are loaded for every lint
REWRITE_DISTANCE = 0.6
GAP_UNITS = 2
MAX_DIFF_CELLS = 4000000       # units(a) × units(b) above this: treat the block as one rewrite
REVIEW_MIN_FLAGS = 10
REVIEW_MAX_UPPER = 0.3
FINAL_MARK = "<<<FINAL>>>"

_DATA_DIR_ARG = None           # --data-dir

_THAI_CLUSTER = "[เ-ไ]?[ก-ฮ][ัิ-ฺ็-๎]*[ะาำๅ]?"
_UNIT_RX = re.compile(r"[A-Za-z][A-Za-z0-9]*|[0-9]+(?:[.,:][0-9]+)*|[๐-๙]+|" + _THAI_CLUSTER
                      + r"|\s+|.", re.S)
_CLUSTER_FULL = re.compile("(?:" + _THAI_CLUSTER + r")\Z")
_PARTICLE_RX = re.compile(r"ครับผม|ครับ|คร้าบ|ค่ะ|คะ(?!แนน)|นะ|จ้ะ|จ้า|คุณ|ท่าน|พี่|ดิฉัน|ฉัน|ผม")
_MALE_RX = re.compile(r"ครับ|คร้าบ")
_FEMALE_RX = re.compile(r"ค่ะ|คะ(?!แนน)")

POLICY_TH = {"keep_en": "คงอังกฤษ", "translit": "ทับศัพท์", "th_en": "ไทย (อังกฤษ)", "translate": "ใช้คำไทย"}
BUCKET_TH = {"formal": "ทางการและกึ่งทางการ", "team": "ทีม", "casual": "กันเอง"}
PARTICLE_TH = {"krap": "ครับ", "ka": "ค่ะ/คะ"}


# --------------------------------------------------------------------------- storage

def data_root() -> Path:
    base = tn._clean_path_arg(_DATA_DIR_ARG) or tn._clean_path_arg(os.environ.get("CLAUDE_PLUGIN_DATA"))
    return (Path(base).expanduser() if base else tn.user_config_dir()) / "learn"


def _snap_dir() -> Path:
    return data_root() / "snapshots"


def _pairs_path() -> Path:
    return data_root() / "pairs.jsonl"


def _decisions_path() -> Path:
    return data_root() / "decisions.json"


def _sha(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8")).hexdigest()


def _ensure_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)
    try:
        os.chmod(str(data_root()), 0o700)  # drafts of work documents: owner only
    except OSError:
        pass


def _write_atomic(path: Path, text: str) -> None:
    _ensure_dir(path.parent)
    tmp = path.with_name(path.name + ".tmp%d" % os.getpid())
    with open(str(tmp), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    os.replace(str(tmp), str(path))


def _read_json(path: Path, default):
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, type(default)) else default
    except Exception:
        return default


def load_pairs() -> list:
    out = []
    try:
        lines = _pairs_path().read_text(encoding="utf-8").splitlines()
    except Exception:
        return out
    for line in lines:
        try:
            pair = json.loads(line)
        except ValueError:
            continue
        if isinstance(pair, dict) and isinstance(pair.get("draft"), str) and isinstance(pair.get("final"), str):
            out.append(pair)
    return out


def _save_pairs(pairs: list) -> None:
    _write_atomic(_pairs_path(), "".join(json.dumps(p, ensure_ascii=False) + "\n" for p in pairs))


def load_decisions() -> dict:
    return _read_json(_decisions_path(), {})


def _save_decisions(decisions: dict) -> None:
    _write_atomic(_decisions_path(), json.dumps(decisions, ensure_ascii=False, indent=1) + "\n")


def iter_snapshots():
    d = _snap_dir()
    if not d.is_dir():
        return
    for f in sorted(d.glob("*.json")):
        snap = _read_json(f, {})
        if isinstance(snap.get("text"), str) and isinstance(snap.get("path"), str):
            yield f, snap


def prune(now: float | None = None) -> None:
    """Drop snapshots older than 30 days and pairs older than 60 days (called on every write)."""
    now = time.time() if now is None else now
    d = _snap_dir()
    if d.is_dir():
        for f in d.glob("*.json"):
            snap = _read_json(f, {})
            if now - float(snap.get("ts") or 0) > SNAPSHOT_TTL_DAYS * 86400:
                try:
                    f.unlink()
                except OSError:
                    pass
    if _pairs_path().is_file():
        pairs = load_pairs()
        keep = [p for p in pairs if now - float(p.get("ts") or 0) <= PAIR_TTL_DAYS * 86400][-MAX_PAIRS:]
        if len(keep) != len(pairs):
            _save_pairs(keep)


def learning_state() -> tuple:
    """(enabled, source). Only the user's own config file can turn capture on: not a project file,
    and not env (a repo's .claude/settings.json can set env vars). A project may still turn it off."""
    cfg, sources, _ = tn.load_config()
    src = sources.get("learn", "default")
    user_on = tn._load_json(tn.user_config_path()).get("learn") == "on"
    if not user_on:
        return False, ("user" if src == "user" else src)
    if cfg.get("learn") == "off":
        return False, src  # a project (or CLI) opted out
    return True, "user"


# --------------------------------------------------------------------------- capture

def save_snapshot(path: Path, text: str, genre: str = "", register: str = "", ts: float | None = None) -> Path:
    key = _sha(str(path))
    snap = {"path": str(path), "ts": time.time() if ts is None else ts, "sha": _sha(text),
            "genre": genre, "register": register, "last_final_sha": "", "text": text}
    target = _snap_dir() / (key + ".json")
    _write_atomic(target, json.dumps(snap, ensure_ascii=False))
    prune()
    return target


def capture_from_hook(payload: dict) -> bool:
    """PostToolUse (Write/Edit/MultiEdit): snapshot the text file Claude just wrote."""
    if not learning_state()[0]:
        return False
    tool_input = payload.get("tool_input") or {}
    raw = tool_input.get("file_path") or tool_input.get("path") or ""
    if not isinstance(raw, str) or not raw:
        return False
    path = Path(raw).expanduser()
    if not path.is_absolute():
        cwd = payload.get("cwd")
        path = Path(cwd if isinstance(cwd, str) and cwd else os.getcwd()) / path
    if path.suffix.lower() not in tn.TEXT_EXTENSIONS or not path.is_file():
        return False
    if path.stat().st_size > MAX_FILE_BYTES:
        return False
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return False
    if tn.thai_chars(tn.mask_non_prose(text)) < MIN_THAI_CHARS:
        return False
    try:
        path = path.resolve()
    except OSError:
        pass
    cfg, _, _ = tn.load_config()
    genre = tn._hook_genre(tool_input)
    save_snapshot(path, text, genre, tn._effective_register(cfg, genre))
    return True


def _valid_genre(genre: str) -> bool:
    return not genre or genre in ((tn.load_presets().get("genres") or {}))


def add_pair(draft: str, final: str, genre: str = "", register: str = "", ts: float | None = None,
             source: str = "add", doc_id: str = "", path_hash: str = "") -> dict:
    """Store one (AI draft, final) pair; a later pair for the same draft replaces it."""
    if not tn.thai_chars(draft):
        raise ValueError("ร่างไม่มีภาษาไทย")
    if not final.strip():
        raise ValueError("ฉบับสุดท้ายว่าง")
    if len(draft) > MAX_TEXT_CHARS or len(final) > MAX_TEXT_CHARS:
        raise ValueError("ข้อความยาวเกิน %d ตัวอักษร" % MAX_TEXT_CHARS)
    if not _valid_genre(genre):
        raise ValueError("ไม่รู้จัก genre %r (ใช้ได้: %s)" % (genre, ", ".join(tn.load_presets().get("genres") or {})))
    if register and register not in tn.REGISTERS:
        register = ""
    if not register:
        cfg, _, _ = tn.load_config()
        register = tn._effective_register(cfg, genre)
    pair = {"id": doc_id or _sha("add\0" + draft)[:12], "ts": time.time() if ts is None else float(ts),
            "source": source, "genre": genre, "register": register, "path_hash": path_hash,
            "draft": draft, "final": final}
    pairs = [p for p in load_pairs() if p.get("id") != pair["id"]] + [pair]
    _save_pairs(pairs)
    prune()
    return pair


def scan(now: float | None = None) -> list:
    """Snapshots whose file the user changed since Claude wrote it become pairs (once per change)."""
    recorded = []
    for f, snap in list(iter_snapshots()):
        path = Path(snap["path"])
        if not path.is_file():
            continue
        try:
            current = path.read_text(encoding="utf-8")
            mtime = path.stat().st_mtime
        except (OSError, UnicodeDecodeError):
            continue
        sha = _sha(current)
        if sha in (snap.get("sha"), snap.get("last_final_sha")):
            continue
        snap["last_final_sha"] = sha
        if tn.thai_chars(current) and tn.thai_chars(snap["text"]):
            try:
                pair = add_pair(snap["text"], current, snap.get("genre") or "", snap.get("register") or "",
                                ts=mtime if now is None else now, source="scan",
                                doc_id=_sha("file\0" + f.stem + "\0" + snap.get("sha", ""))[:12],
                                path_hash=f.stem)
                recorded.append(pair["id"])
            except ValueError:
                pass
        _write_atomic(f, json.dumps(snap, ensure_ascii=False))
    prune()
    return recorded


# --------------------------------------------------------------------------- diff

def _units(text: str) -> list:
    return [(m.start(), m.end(), m.group(0)) for m in _UNIT_RX.finditer(text)]


def _is_cluster(unit) -> bool:
    return bool(_CLUSTER_FULL.match(unit[2]))


def _merge_ops(ops: list, ua: list) -> list:
    """Merge adjacent changes, and changes separated by ≤ GAP_UNITS Thai clusters."""
    out = []
    for op in ops:
        tag, i1, i2, j1, j2 = op
        if tag != "equal" and out:
            last = out[-1]
            if last[0] != "equal":
                out[-1] = ("replace", last[1], i2, last[3], j2)
                continue
            if (len(out) >= 2 and last[2] - last[1] <= GAP_UNITS
                    and all(_is_cluster(ua[k]) for k in range(last[1], last[2]))):
                prev = out[-2]
                out[-2:] = [("replace", prev[1], i2, prev[3], j2)]
                continue
        out.append(op)
    return out


def _span(units: list, k1: int, k2: int, length: int) -> tuple:
    start = units[k1][0] if k1 < len(units) else length
    end = units[k2 - 1][1] if k2 > k1 else start
    return start, end


_LINE_RX = re.compile(r"[^\n]*\n|[^\n]+")
_CHUNK_RX = re.compile(r"\S+\s*|\s+")   # whitespace-separated chunk with its trailing space
_LEVELS = (_LINE_RX, _CHUNK_RX, _UNIT_RX)


def _tokens(rx, text: str) -> list:
    return [(m.start(), m.end(), m.group(0)) for m in rx.finditer(text)]


def _diff(a: str, b: str) -> tuple:
    """Non-equal regions (a1, a2, b1, b2) between two texts and the number of matched chars.
    Diffed level by level (lines → whitespace chunks → units) so only changed parts reach the
    fine-grained unit diff; long files and long one-line paragraphs stay fast."""
    regions = []
    matched = _diff_level(a, b, 0, 0, 0, regions)
    return regions, matched


def _diff_level(a: str, b: str, abase: int, bbase: int, level: int, regions: list) -> int:
    ta, tb = _tokens(_LEVELS[level], a), _tokens(_LEVELS[level], b)
    # common prefix/suffix first: cheap, and keeps the quadratic matcher on the changed middle
    pre = 0
    while pre < len(ta) and pre < len(tb) and ta[pre][2] == tb[pre][2]:
        pre += 1
    suf = 0
    while suf < len(ta) - pre and suf < len(tb) - pre and ta[-1 - suf][2] == tb[-1 - suf][2]:
        suf += 1
    matched = (ta[pre - 1][1] if pre else 0) + ((len(a) - ta[len(ta) - suf][0]) if suf else 0)
    ma, mb = ta[pre:len(ta) - suf], tb[pre:len(tb) - suf]
    a0 = ma[0][0] if ma else (ta[pre][0] if pre < len(ta) else len(a))
    b0 = mb[0][0] if mb else (tb[pre][0] if pre < len(tb) else len(b))
    a_mid, b_mid = a[a0:a0 + sum(len(t[2]) for t in ma)], b[b0:b0 + sum(len(t[2]) for t in mb)]
    if not ma or not mb or len(ma) * len(mb) > MAX_DIFF_CELLS:
        if a_mid != b_mid:
            regions.append((abase + a0, abase + a0 + len(a_mid), bbase + b0, bbase + b0 + len(b_mid)))
        return matched
    ops = difflib.SequenceMatcher(None, [t[2] for t in ma], [t[2] for t in mb], autojunk=False).get_opcodes()
    if level < len(_LEVELS) - 1:
        for tag, i1, i2, j1, j2 in ops:
            s1, e1 = _span(ma, i1, i2, len(a_mid) + a0)
            s2, e2 = _span(mb, j1, j2, len(b_mid) + b0)
            if tag == "equal":
                matched += e1 - s1
            elif i1 == i2 or j1 == j2:
                regions.append((abase + s1, abase + e1, bbase + s2, bbase + e2))
            else:
                matched += _diff_level(a[s1:e1], b[s2:e2], abase + s1, bbase + s2, level + 1, regions)
        return matched
    for tag, i1, i2, j1, j2 in _merge_ops(ops, ma):
        s1, e1 = _span(ma, i1, i2, len(a_mid) + a0)
        s2, e2 = _span(mb, j1, j2, len(b_mid) + b0)
        if tag == "equal":
            matched += e1 - s1
        else:
            regions.append((abase + s1, abase + e1, bbase + s2, bbase + e2))
    return matched


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip().lower()


def _alnum(text: str) -> str:
    return re.sub(r"[^0-9a-zก-๛]", "", text.lower())


def extract_edits(draft: str, final: str) -> tuple:
    """(edits, distance). distance = 1 − 2·matched/(len(draft)+len(final)) on the masked texts:
    SequenceMatcher.ratio() computed through the line → unit diff, so long files stay fast."""
    a, b = tn.mask_non_prose(draft), tn.mask_non_prose(final)
    regions, matched = _diff(a, b)
    total = len(a) + len(b)
    distance = 1.0 - (2.0 * matched / total) if total else 0.0
    edits = []
    for a1, a2, b1, b2 in regions:
        if a[a1:a2] == b[b1:b2]:
            continue
        edits.append({"before": _norm(a[a1:a2]), "after": _norm(b[b1:b2]), "a1": a1, "a2": a2, "b1": b1, "b2": b2})
    return edits, round(max(0.0, distance), 4)


# --------------------------------------------------------------------------- classify

def _policy_in(row: dict, text: str, allow_free: bool):
    """(policy, rendering) of the form `text` uses for a glossary term, or None."""
    if not text:
        return None
    rx, _ = tn._term_regex([row])
    eng = bool(rx and rx.search(text))
    th, tl, off = row.get("th", ""), row.get("translit", ""), row.get("th_official", "")

    def has(s):
        return bool(s) and s in text
    if eng and has(th):
        return ("th_en", "")
    if eng and has(off):
        return ("th_en", off)
    if eng:
        return ("keep_en", "")
    if has(tl):
        return ("translit", "")
    if has(th):
        return ("translate", "")
    if has(off):
        return ("translate", off)
    if (allow_free and not re.search(r"[A-Za-z]", text) and tn.thai_chars(text) >= 2 and len(text) <= 20
            and text not in tn._split_multi(row.get("avoid", ""))):
        return ("translate", text)
    return None


class TermFinder(object):
    """thai_native.find_terms() with the glossary regex built once: mine() classifies hundreds of
    edits, and find_terms rebuilds a regex of every term and alias on each call."""

    def __init__(self, rows: list):
        self.rx, self.names = tn._term_regex(rows)
        self.thai = []
        for row in rows:
            forms = [f for f in [row.get("th", ""), row.get("translit", "")] + tn._split_multi(row.get("avoid", ""))
                     if f and len(f) >= 4 and tn.THAI_RE.search(f)]
            if forms:
                self.thai.append((row, forms))

    def find(self, text: str) -> list:
        found, seen = [], set()
        if self.rx:
            for m in self.rx.finditer(text):
                row = self.names[m.group(1).lower()]
                if row["term"] not in seen:
                    seen.add(row["term"])
                    found.append(row)
        if tn.THAI_RE.search(text):
            for row, forms in self.thai:
                if row["term"] not in seen and any(f in text for f in forms):
                    seen.add(row["term"])
                    found.append(row)
        return found


def _term_change(before: str, after: str, rows, cfg: dict, register: str):
    """(row, policy, rendering) when the edit switches a glossary term to another form; "ok" when
    the user only restored what the glossary already says; None when no term is involved.
    `rows` is the glossary or a TermFinder built from it."""
    finder = rows if isinstance(rows, TermFinder) else TermFinder(rows)
    rb = finder.find(before) if before else []
    ra = finder.find(after) if after else []
    if not rb and not ra:
        return None
    in_b = {r["term"] for r in rb}
    in_a = {r["term"] for r in ra}
    ordered = ([r for r in ra if r["term"] in in_b] + [r for r in ra if r["term"] not in in_b]
               + [r for r in rb if r["term"] not in in_a])
    for row in ordered:
        got = _policy_in(row, after, row["term"] in in_b)
        if not got:
            continue
        prev = _policy_in(row, before, False)
        if prev and prev[0] == got[0]:
            continue  # same form on both sides: the edit is about something else
        policy, rendering = tn.resolve_term(row, register, cfg)
        if policy == got[0] and (not got[1] or got[1] in rendering):
            return "ok"
        return row, got[0], got[1]
    return None


def _particle_value(before: str, after: str) -> str:
    if _FEMALE_RX.search(before) and _MALE_RX.search(after) and not _FEMALE_RX.search(after):
        return "krap"
    if _MALE_RX.search(before) and _FEMALE_RX.search(after) and not _MALE_RX.search(after):
        return "ka"
    return ""


def classify(edit: dict, rows, cfg: dict, register: str) -> dict:
    """Kind and counting key of one edit (rows: glossary list or TermFinder)."""
    before, after = edit["before"], edit["after"]
    if _alnum(before) == _alnum(after):
        return {"kind": "punct"}
    if ((_PARTICLE_RX.search(before) or _PARTICLE_RX.search(after))
            and _alnum(_PARTICLE_RX.sub("", before)) == _alnum(_PARTICLE_RX.sub("", after))):
        value = _particle_value(before, after)
        if value:
            return {"kind": "particle", "key": ("particle", "", value), "value": value}
        return {"kind": "note", "key": ("note", before, after)}
    term = _term_change(before, after, rows, cfg, register)
    if term == "ok":
        return {"kind": "term-ok"}
    if term:
        row, policy, rendering = term
        bucket = tn.register_bucket(register)
        return {"kind": "term", "key": ("term", row["term"].lower(), "%s:%s@%s" % (policy, rendering, bucket)),
                "row": row, "policy": policy, "rendering": rendering, "bucket": bucket}
    if len(before) > 60 or len(after) > 60:
        return {"kind": "rewrite"}
    if not before:
        return {"kind": "insert"}
    if not after:
        if tn.thai_chars(before) >= 4:
            return {"kind": "delete", "key": ("delete", before, "")}
        return {"kind": "minor"}
    if len(before) <= 20 and len(after) <= 20 and tn.thai_chars(before) >= 2:
        return {"kind": "replace", "key": ("replace", before, after)}
    return {"kind": "other"}


# --------------------------------------------------------------------------- mine

def wilson(k: int, n: int, z: float = Z) -> tuple:
    """Wilson score interval (lower, upper) for k successes out of n."""
    if n <= 0:
        return 0.0, 1.0
    p = float(k) / n
    denom = 1 + z * z / n
    centre = p + z * z / (2 * n)
    margin = z * math.sqrt(p * (1 - p) / n + z * z / (4.0 * n * n))
    return max(0.0, (centre - margin) / denom), min(1.0, (centre + margin) / denom)


def proposal_id(key: tuple) -> str:
    return _sha("\0".join(key))[:8]


def _day(ts: float) -> str:
    return time.strftime("%Y-%m-%d", time.localtime(float(ts)))


def _context(text: str, start: int, end: int, width: int = 24) -> str:
    """The edited span with up to `width` chars of its line on each side; when the window cuts the
    line, drop the partial word at the cut if a space is near."""
    left_lines = text[max(0, start - width):start].split("\n")
    right_lines = text[end:end + width].split("\n")
    left, right = left_lines[-1], right_lines[0]
    if len(left_lines) == 1 and start - width > 0 and text[start - width - 1] != "\n" and " " in left[:-1]:
        left = left[left.index(" ") + 1:]
    if len(right_lines) == 1 and end + width < len(text) and text[end + width] != "\n" and " " in right[1:]:
        right = right[:right.rindex(" ")]
    return (left + text[start:end] + right).strip()


def _phrase_pattern(phrase: str) -> str:
    rx = r"\s+".join(re.escape(p) for p in phrase.split(" "))
    if re.match(r"[a-z0-9]", phrase):
        rx = r"(?<![A-Za-z0-9_])" + rx
    if re.search(r"[a-z0-9]$", phrase):
        rx += r"(?![A-Za-z0-9_])"
    return rx


def _lint_rule(pid: str, kind: str, before: str, after: str, examples: list) -> dict:
    flags = "i" if re.search(r"[a-z]", before) else ""
    pattern = _phrase_pattern(before)
    rx = re.compile(pattern, re.M | (re.I if flags else 0))
    if kind == "delete":
        category = "translationese" if re.search(r"การ|ความ|ซึ่ง|โดย|ได้รับ|ถูก", before) else "ai-ism"
        message, fix = 'มักตัด "%s" ออกตอนแก้ร่าง (thai-learn)' % before, "ตัดออก"
    else:
        category = "translationese"
        message, fix = 'มักแก้ "%s" เป็น "%s" ตอนแก้ร่าง (thai-learn)' % (before, after), 'ใช้ "%s"' % after
    bad, good = [], []
    for b, g in examples:
        if b and b not in bad and rx.search(tn.mask_non_prose(b)) and len(bad) < 2:
            bad.append(b)
        if g and g not in good and not rx.search(tn.mask_non_prose(g)) and len(good) < 2:
            good.append(g)
    rule = {"id": "L-" + pid, "category": category, "severity": "info", "pattern": pattern,
            "message": message, "fix": fix, "examples": {"bad": bad, "good": good},
            "learned": {"kind": kind, "before": before, "after": after}}  # ts stamped by apply
    if flags:
        rule["flags"] = flags
    return rule


def _summary(kind: str, info: dict) -> str:
    if kind == "term":
        befores = ", ".join('"%s"' % b for b in info["befores"][:2] if b)
        rendering = info["rendering"] or tn.resolve_term(dict(info["row"]), _bucket_register(info["bucket"]),
                                                         {"term_overrides": {info["row"]["term"].lower(): info["policy"]}})[1]
        return "%s: %s (%s) ในงานระดับ%s%s" % (info["row"]["term"], POLICY_TH[info["policy"]], rendering,
                                               BUCKET_TH[info["bucket"]], (" แทน " + befores) if befores else "")
    if kind == "delete":
        return 'เตือนเมื่อเจอ "%s" (มักตัดออก) เป็นกฎ lint ส่วนตัว ระดับ info' % info["before"]
    if kind == "replace":
        return 'เตือนเมื่อเจอ "%s" และแนะนำ "%s" เป็นกฎ lint ส่วนตัว ระดับ info' % (info["before"], info["after"])
    if kind == "particle":
        return "ตั้งคำลงท้ายเป็น %s (particle=%s)" % (PARTICLE_TH[info["value"]], info["value"])
    if not info["after"]:
        return 'ข้อสังเกต: มักลบ "%s" ออก (ไม่มีค่าให้ตั้งอัตโนมัติ)' % info["before"]
    return 'ข้อสังเกต: มักเปลี่ยน "%s" เป็น "%s" (ไม่มีค่าให้ตั้งอัตโนมัติ)' % (info["before"] or "∅", info["after"])


def _bucket_register(bucket: str) -> str:
    return {"formal": "business", "casual": "casual"}.get(bucket, "team")


def _term_seen(row: dict, policy: str, rendering: str, masked: str) -> bool:
    """The draft writes this term in some form other than the proposed one."""
    text = masked
    if policy == "keep_en":
        rx, _ = tn._term_regex([row])
        text = rx.sub(" ", text) if rx else text
    else:
        cfg = {"term_overrides": {row["term"].lower(): {"policy": policy, ("translit" if policy == "translit" else "th"): rendering}
                                  if rendering else policy}}
        shown = tn.resolve_term(row, "team", cfg)[1]
        if shown:
            text = text.replace(shown, " ")
    return bool(tn.find_terms(text, [row]))


def mine(include_all: bool = False) -> dict:
    pairs = load_pairs()
    decisions = load_decisions()
    cfg, _, _ = tn.load_config()
    finder = TermFinder(tn.load_glossary())
    rules = tn.load_patterns()
    drafts = []
    keys = {}
    punct_docs, rewrites, mined = set(), 0, 0
    for pair in pairs:
        register = pair.get("register") or "team"
        masked = tn.mask_non_prose(pair["draft"])
        drafts.append({"id": pair.get("id"), "bucket": tn.register_bucket(register), "masked": masked,
                       "norm": _norm(masked)})
        if pair["draft"] == pair["final"]:
            continue
        edits, distance = extract_edits(pair["draft"], pair["final"])
        if distance > REWRITE_DISTANCE:
            rewrites += 1
            continue
        mined += 1
        for e in edits:
            c = classify(e, finder, cfg, register)
            if c["kind"] == "punct":
                punct_docs.add(pair.get("id"))
            if "key" not in c:
                continue
            info = keys.setdefault(c["key"], dict(c, before=c["key"][1], after=c["key"][2], docs=set(), days=set(),
                                                   examples=[], befores=[]))
            if c["kind"] == "term":
                info["before"], info["after"] = c["row"]["term"], c["key"][2]
                if e["before"] not in info["befores"]:
                    info["befores"].append(e["before"])
            else:
                info["before"], info["after"] = e["before"], e["after"]
            info["docs"].add(pair.get("id"))
            info["days"].add(_day(pair.get("ts") or 0))
            if len(info["examples"]) < 4:
                info["examples"].append((_context(pair["draft"], e["a1"], e["a2"]),
                                         _context(pair["final"], e["b1"], e["b2"])))

    regex_rules = []
    for rule in rules:  # rules that already flag a single use of a phrase (not frequency rules)
        if (rule.get("type", "regex") == "regex" and not rule.get("disabled") and rule.get("max_per_1k") is None
                and int(rule.get("min_count", 1)) <= 1):
            try:
                regex_rules.append((rule.get("id"), re.compile(rule["pattern"], re.M | (re.I if "i" in str(rule.get("flags", "")) else 0))))
            except (re.error, KeyError):
                pass
    proposals, candidates, covered = [], [], []
    for key, info in keys.items():
        kind, pid = key[0], proposal_id(key)
        if pid in decisions:
            continue
        if kind == "particle" and cfg.get("particle") == info["value"]:
            continue
        if kind in ("delete", "replace"):
            hit = next((rid for rid, rx in regex_rules if rx.search(info["before"])), None)
            if hit:
                covered.append({"before": info["before"], "rule": hit})
                continue
        seen = set(info["docs"])
        for d in drafts:
            if kind == "term":
                if d["bucket"] == info["bucket"] and _term_seen(info["row"], info["policy"], info["rendering"], d["masked"]):
                    seen.add(d["id"])
            elif kind == "particle":
                if (tn._FEMALE_RX if info["value"] == "krap" else tn._MALE_RX).search(d["masked"]):
                    seen.add(d["id"])
            elif not info["before"] or info["before"] in d["norm"]:
                seen.add(d["id"])
        n_docs, n_seen, n_days = len(info["docs"]), len(seen), len(info["days"])
        lower = wilson(n_docs, n_seen)[0]
        eligible = n_docs >= MIN_DOCS and n_days >= MIN_DAYS and lower >= MIN_LOWER
        prop = {"id": pid, "kind": kind, "before": info["before"], "after": info["after"],
                "edit_docs": n_docs, "seen_docs": n_seen, "days": n_days, "wilson_lower": round(lower, 3),
                "eligible": eligible, "evidence_th": "แก้ %d จาก %d เอกสาร ใน %d วัน" % (n_docs, n_seen, n_days),
                "summary_th": _summary(kind, info)}
        if kind == "term":
            prop["action"] = "term_override"
            prop["change"] = {"term": info["row"]["term"], "policy": info["policy"], "rendering": info["rendering"],
                              "bucket": info["bucket"], "seen_as": info["befores"][:5]}
        elif kind in ("delete", "replace"):
            prop["action"] = "lint_rule"
            prop["change"] = {"rule": _lint_rule(pid, kind, info["before"], info["after"], info["examples"])}
        elif kind == "particle":
            prop["action"] = "config"
            prop["change"] = {"key": "particle", "value": info["value"]}
        else:
            prop["action"] = "note"
            prop["change"] = {}
        if info["examples"]:
            prop["example"] = {"bad": info["examples"][0][0], "good": info["examples"][0][1]}
        (proposals if eligible else candidates).append(prop)
    order = lambda p: (-p["wilson_lower"], -p["edit_docs"], p["id"])  # noqa: E731
    proposals.sort(key=order)
    candidates.sort(key=order)
    out = {"pairs": len(pairs), "edited_pairs": sum(1 for p in pairs if p["draft"] != p["final"]),
           "mined_pairs": mined, "rewrites_skipped": rewrites,
           "thresholds": {"min_docs": MIN_DOCS, "min_days": MIN_DAYS, "min_wilson_lower": MIN_LOWER, "z": Z},
           "proposals": proposals, "candidates": len(candidates), "covered_by_rules": covered,
           "evidence_only": {"punctuation_docs": len(punct_docs)}}
    if include_all:
        out["candidate_list"] = candidates
    return out


# --------------------------------------------------------------------------- apply / reject

def _record(decisions: dict, prop: dict, decision: str, target: str = "") -> None:
    decisions[prop["id"]] = {"decision": decision, "ts": int(time.time()), "kind": prop["kind"],
                             "before": prop["before"], "after": prop["after"], "target": target}


def _apply_one(prop: dict) -> str:
    action, change = prop["action"], prop["change"]
    if action == "term_override":
        path = tn.user_config_path()
        data = tn._load_json(path) if path.is_file() else {}
        tn.set_term_override(data, change["term"], change["policy"], change["rendering"], change["bucket"])
        tn.save_config_file(path, data)
        return "%s term_overrides.%s.%s_policy" % (path, change["term"].lower(), change["bucket"])
    if action == "config":
        path = tn.user_config_path()
        data = tn._load_json(path) if path.is_file() else {}
        data[change["key"]] = change["value"]
        tn.save_config_file(path, data)
        return "%s %s=%s" % (path, change["key"], change["value"])
    if action == "lint_rule":
        path = tn.local_patterns_path()
        data = tn._load_json(path) if path.is_file() else {}
        local = data.get("rules") if isinstance(data.get("rules"), list) else []
        rule = json.loads(json.dumps(change["rule"]))
        rule.setdefault("learned", {})["ts"] = int(time.time())  # proposals stay identical between runs
        if not any(isinstance(r, dict) and r.get("id") == rule["id"] for r in local):
            if len(local) >= MAX_LOCAL_RULES:
                raise ValueError("กฎ lint ส่วนตัวครบ %d ข้อแล้ว ลบข้อที่ไม่ใช้ใน %s ก่อน" % (MAX_LOCAL_RULES, path))
            local.append(rule)
        data.setdefault("_comment", "Personal lint rules written by thai-learn (learn apply). Same schema as "
                        "skills/thai-writing/assets/patterns.json; edit or delete rules freely.")
        data["rules"] = local
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        return "%s %s" % (path, rule["id"])
    return ""  # note: nothing to write


def apply_ids(ids: list) -> tuple:
    """(lines, ok). Only proposals that pass the thresholds can be applied."""
    result = mine(include_all=True)
    by_id = {p["id"]: p for p in result["proposals"]}
    pending = {p["id"] for p in result.get("candidate_list", [])}
    decisions = load_decisions()
    lines, ok = [], True
    for pid in ids:
        if pid in decisions:
            lines.append("[%s] ตัดสินไปแล้ว (%s)" % (pid, decisions[pid].get("decision")))
            continue
        prop = by_id.get(pid)
        if not prop:
            ok = False
            lines.append("[%s] %s" % (pid, "ยังไม่ผ่านเกณฑ์ จึงยังรับไม่ได้" if pid in pending else "ไม่พบข้อเสนอนี้"))
            continue
        try:
            target = _apply_one(prop)
        except ValueError as exc:
            ok = False
            lines.append("[%s] %s" % (pid, exc))
            continue
        _record(decisions, prop, "accepted", target)
        lines.append("[%s] รับแล้ว: %s%s" % (pid, prop["summary_th"], (" → " + target) if target else ""))
    _save_decisions(decisions)
    prune()
    return lines, ok


def reject_ids(ids: list) -> tuple:
    result = mine(include_all=True)
    by_id = {p["id"]: p for p in result["proposals"] + result.get("candidate_list", [])}
    decisions = load_decisions()
    lines, ok = [], True
    for pid in ids:
        if pid in decisions:
            lines.append("[%s] ตัดสินไปแล้ว (%s)" % (pid, decisions[pid].get("decision")))
            continue
        prop = by_id.get(pid)
        if not prop:
            ok = False
            lines.append("[%s] ไม่พบข้อเสนอนี้" % pid)
            continue
        _record(decisions, prop, "rejected")
        lines.append("[%s] ไม่รับ จะไม่เสนออีก: %s" % (pid, prop["summary_th"]))
    _save_decisions(decisions)
    prune()
    return lines, ok


# --------------------------------------------------------------------------- status / stats

def _dir_bytes(path: Path) -> int:
    total = 0
    if path.is_dir():
        for f in path.rglob("*"):
            try:
                total += f.stat().st_size if f.is_file() else 0
            except OSError:
                pass
    return total


def status_info() -> dict:
    enabled, source = learning_state()
    cfg, _, _ = tn.load_config()
    snaps = list(iter_snapshots())
    pending = 0
    for _, snap in snaps:
        path = Path(snap["path"])
        try:
            if path.is_file() and _sha(path.read_text(encoding="utf-8")) not in (snap.get("sha"), snap.get("last_final_sha")):
                pending += 1
        except (OSError, UnicodeDecodeError):
            pass
    pairs = load_pairs()
    decisions = load_decisions()
    local = tn._load_json(tn.local_patterns_path()) if tn.local_patterns_path().is_file() else {}
    return {"enabled": enabled, "learn": cfg.get("learn", "off"), "source": source,
            "project_setting_ignored": source in ("project", "env") and not enabled
            and tn._load_json(tn.user_config_path()).get("learn") != "on",
            "project_turned_off": source == "project" and not enabled
            and tn._load_json(tn.user_config_path()).get("learn") == "on",
            "data_dir": str(data_root()), "snapshots": len(snaps), "pending_scan": pending,
            "pairs": len(pairs), "edited_pairs": sum(1 for p in pairs if p["draft"] != p["final"]),
            "days": len({_day(p.get("ts") or 0) for p in pairs}),
            "decisions": {"accepted": sum(1 for d in decisions.values() if d.get("decision") == "accepted"),
                          "rejected": sum(1 for d in decisions.values() if d.get("decision") == "rejected")},
            "local_rules": len(local.get("rules") or []) if isinstance(local.get("rules"), list) else 0,
            "local_rules_file": str(tn.local_patterns_path()), "bytes": _dir_bytes(data_root()),
            "retention_days": {"snapshots": SNAPSHOT_TTL_DAYS, "pairs": PAIR_TTL_DAYS},
            "thresholds": {"min_docs": MIN_DOCS, "min_days": MIN_DAYS, "min_wilson_lower": MIN_LOWER, "z": Z}}


def _flagged_spans(text: str, cfg: dict, register: str, genre: str, rules: list, glossary: list) -> list:
    """(rule id, start, end) for every span lint_text would flag (all hits, no report limit)."""
    masked = tn.mask_non_prose(text)
    n_thai = tn.thai_chars(masked)
    ctx = {"cfg": cfg, "register": register, "genre": genre, "glossary": glossary, "rules": rules}
    out = []
    for rule in rules:
        if rule.get("disabled") or not tn._rule_applies(rule, register, genre):
            continue
        rtype = rule.get("type", "regex")
        hits = []
        if rtype == "regex":
            try:
                rx = re.compile(rule["pattern"], re.M | (re.I if "i" in str(rule.get("flags", "")) else 0))
            except (re.error, KeyError):
                continue
            hits = [(m.start(), m.end()) for m in rx.finditer(masked) if m.end() > m.start()]
        elif rtype.startswith("builtin:"):
            hits = [(s, e) for s, e, _ in tn._builtin_checks(rtype.split(":", 1)[1], rule, text, masked, ctx)]
        if not hits:
            continue
        density, min_count = rule.get("max_per_1k"), rule.get("min_count", 1)
        if density is not None or min_count > 1:
            per_1k = (len(hits) * 1000.0 / n_thai) if n_thai else float(len(hits))
            if len(hits) < min_count or (density is not None and per_1k <= density):
                continue
        out.extend((rule.get("id", "?"), s, e) for s, e in hits)
    return out


def _changed(start: int, end: int, regions: list) -> bool:
    for a1, a2, _, _ in regions:
        if a1 < a2 and a1 < end and start < a2:
            return True
        if a1 == a2 and start < a1 < end:
            return True
    return False


def stats_info() -> dict:
    pairs = load_pairs()
    cfg, _, _ = tn.load_config()
    rules = tn.load_patterns()
    glossary = tn.load_glossary()
    by_genre, by_week, all_d = {}, {}, []
    rule_stats = {}
    for pair in pairs:
        a, b = tn.mask_non_prose(pair["draft"]), tn.mask_non_prose(pair["final"])
        regions, matched = _diff(a, b)
        total = len(a) + len(b)
        dist = 1.0 - 2.0 * matched / total if total else 0.0
        all_d.append(dist)
        by_genre.setdefault(pair.get("genre") or "-", []).append(dist)
        year, week, _ = datetime.date.fromtimestamp(float(pair.get("ts") or 0)).isocalendar()
        by_week.setdefault("%d-W%02d" % (year, week), []).append(dist)
        register = pair.get("register") or "team"
        for rid, s, e in _flagged_spans(pair["draft"], cfg, register, pair.get("genre") or "", rules, glossary):
            st = rule_stats.setdefault(rid, [0, 0])
            st[0] += 1
            st[1] += 1 if _changed(s, e, regions) else 0

    def med(values):
        return round(statistics.median(values), 3) if values else 0.0
    lint = []
    for rid, (flagged, changed) in sorted(rule_stats.items()):
        lo, up = wilson(changed, flagged)
        lint.append({"rule": rid, "flagged": flagged, "changed": changed, "rate": round(changed / float(flagged), 3),
                     "wilson_upper": round(up, 3),
                     "review": flagged >= REVIEW_MIN_FLAGS and up < REVIEW_MAX_UPPER})
    return {"pairs": len(pairs), "edited_pairs": sum(1 for d in all_d if d > 0), "median_edit": med(all_d),
            "genres": {g: {"pairs": len(v), "median_edit": med(v)} for g, v in sorted(by_genre.items())},
            "weeks": {w: {"pairs": len(v), "median_edit": med(v)} for w, v in sorted(by_week.items())},
            "lint_acceptance": lint}


def forget() -> str:
    root = data_root()
    if root.is_dir():
        shutil.rmtree(str(root))
        return "ลบข้อมูล thai-learn แล้ว: %s (กฎและค่าที่รับไปแล้วยังอยู่ใน config ของคุณ)" % root
    return "ไม่มีข้อมูล thai-learn ให้ลบ (%s)" % root


# --------------------------------------------------------------------------- cli

def _parse_ts(value: str) -> float:
    try:
        return float(value)
    except ValueError:
        return time.mktime(time.strptime(value, "%Y-%m-%d")) + 12 * 3600


def _read_add_input(args) -> tuple:
    if args.draft or args.draft_text is not None:
        draft = Path(args.draft).read_text(encoding="utf-8") if args.draft else args.draft_text
        if args.final:
            final = Path(args.final).read_text(encoding="utf-8")
        elif args.final_text is not None:
            final = args.final_text
        else:
            raise ValueError("ต้องมี --final หรือ --final-text")
        return draft, final, {}
    if sys.stdin is None or sys.stdin.isatty():
        raise ValueError("ใส่ --draft/--final หรือส่งข้อความทาง stdin")
    raw = sys.stdin.read()
    if raw.lstrip().startswith("{"):
        try:
            data = json.loads(raw)
        except ValueError as exc:
            raise ValueError("stdin JSON อ่านไม่ได้: %s" % exc)
        if not isinstance(data, dict) or not isinstance(data.get("draft"), str) or not isinstance(data.get("final"), str):
            raise ValueError('stdin JSON ต้องมี "draft" และ "final"')
        return data["draft"], data["final"], data
    parts = re.split(r"^[ \t]*" + re.escape(FINAL_MARK) + r"[ \t]*\r?\n?", raw, maxsplit=1, flags=re.M)
    if len(parts) != 2:
        raise ValueError("stdin ต้องเป็น JSON หรือ ร่าง + บรรทัด %s + ฉบับสุดท้าย" % FINAL_MARK)
    return parts[0].rstrip("\n"), parts[1].rstrip("\n"), {}


def cmd_status(args) -> int:
    info = status_info()
    if args.json:
        print(json.dumps(info, ensure_ascii=False, indent=1))
        return 0
    state = "เปิด" if info["enabled"] else "ปิด"
    hint = "" if info["enabled"] else " (เปิดด้วย: thai_native.py config set learn on)"
    if info["project_setting_ignored"]:
        hint = " (ค่า learn จากไฟล์ project หรือ env เปิดแทนไม่ได้ ต้องเปิดเองใน config ของผู้ใช้)"
    elif info.get("project_turned_off"):
        hint = " (ไฟล์ .thai-native/config.json ของ project นี้ปิดไว้)"
    print("thai-learn · เก็บจากไฟล์ที่ Claude เขียนอัตโนมัติ: %s%s" % (state, hint))
    print("ที่เก็บ: %s (อยู่ในเครื่องนี้เท่านั้น · %d KB · snapshot เก็บ %d วัน คู่เก็บ %d วัน)" % (
        info["data_dir"], info["bytes"] // 1024, SNAPSHOT_TTL_DAYS, PAIR_TTL_DAYS))
    print("snapshot %d (รอ scan %d) · คู่ร่าง/ฉบับแก้ %d (มีการแก้ %d) จาก %d วัน" % (
        info["snapshots"], info["pending_scan"], info["pairs"], info["edited_pairs"], info["days"]))
    print("ตัดสินแล้ว: รับ %d · ไม่รับ %d · กฎ lint ส่วนตัว %d ข้อ" % (
        info["decisions"]["accepted"], info["decisions"]["rejected"], info["local_rules"]))
    return 0


def cmd_add(args) -> int:
    try:
        draft, final, meta = _read_add_input(args)
        ts = args.ts or meta.get("ts")
        ts = _parse_ts(str(ts)) if ts not in (None, "") else None
        pair = add_pair(draft, final, args.genre or meta.get("genre") or "", args.register or meta.get("register") or "",
                        ts=ts)
    except (OSError, ValueError) as exc:
        print("learn add: %s" % exc, file=sys.stderr)
        return 2
    edits, distance = extract_edits(pair["draft"], pair["final"])
    if not edits:
        print("บันทึกแล้ว [%s] ไม่มีส่วนที่แก้ (ยังนับเป็นร่างที่ใช้ได้เลย) · รวม %d คู่" % (pair["id"], len(load_pairs())))
    else:
        print("บันทึกแล้ว [%s] แก้ %d จุด ระยะแก้ %.2f · genre=%s register=%s · รวม %d คู่" % (
            pair["id"], len(edits), distance, pair["genre"] or "-", pair["register"], len(load_pairs())))
    return 0


def cmd_scan(args) -> int:
    recorded = scan()
    print("scan: พบไฟล์ที่ถูกแก้หลัง Claude เขียน %d ไฟล์%s" % (
        len(recorded), (" (" + ", ".join(recorded) + ")") if recorded else ""))
    return 0


def cmd_mine(args) -> int:
    result = mine(include_all=args.all)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=1))
        return 0
    props = result["proposals"]
    print("learn mine: %d ข้อเสนอ จาก %d คู่ (มีการแก้ %d) · ยังไม่ผ่านเกณฑ์ %d · เกณฑ์ ≥ %d เอกสาร ≥ %d วัน Wilson ≥ %.1f" % (
        len(props), result["pairs"], result["edited_pairs"], result["candidates"], MIN_DOCS, MIN_DAYS, MIN_LOWER))
    for p in props + (result.get("candidate_list") or []):
        print("[%s] %s%s · %s (Wilson %.2f)" % (p["id"], "" if p["eligible"] else "(ยังไม่ผ่าน) ", p["summary_th"],
                                              p["evidence_th"], p["wilson_lower"]))
        if p.get("example"):
            print("     ❌ %s\n     ✅ %s" % (p["example"]["bad"], p["example"]["good"]))
    return 0


def cmd_apply(args) -> int:
    lines, ok = apply_ids(args.ids)
    print("\n".join(lines))
    return 0 if ok else 1


def cmd_reject(args) -> int:
    lines, ok = reject_ids(args.ids)
    print("\n".join(lines))
    return 0 if ok else 1


def cmd_stats(args) -> int:
    info = stats_info()
    if args.json:
        print(json.dumps(info, ensure_ascii=False, indent=1))
        return 0
    print("learn stats: %d คู่ (มีการแก้ %d) · ระยะแก้ median %.3f (1 − similarity, 0 = ไม่ได้แก้)" % (
        info["pairs"], info["edited_pairs"], info["median_edit"]))
    for g, v in info["genres"].items():
        print("  genre %-14s %3d คู่  median %.3f" % (g, v["pairs"], v["median_edit"]))
    for w, v in info["weeks"].items():
        print("  สัปดาห์ %-11s %3d คู่  median %.3f" % (w, v["pairs"], v["median_edit"]))
    if info["lint_acceptance"]:
        print("อัตรารับของกฎ lint (จุดที่เตือนในร่างแล้วผู้ใช้แก้ / จุดที่เตือนทั้งหมด):")
        for r in info["lint_acceptance"]:
            print("  %-12s %3d/%-3d %.2f%s" % (r["rule"], r["changed"], r["flagged"], r["rate"],
                                             "  ← ทบทวน (upper %.2f)" % r["wilson_upper"] if r["review"] else ""))
    return 0


def cmd_forget(args) -> int:
    print(forget())
    return 0


def build_parser() -> argparse.ArgumentParser:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--data-dir", dest="data_dir", default=argparse.SUPPRESS,
                        help="plugin data dir (default: $CLAUDE_PLUGIN_DATA, else the user config dir)")
    p = argparse.ArgumentParser(prog="thai_native.py learn", parents=[common],
                                description="learn from your edits to AI-written Thai (local only)")
    sub = p.add_subparsers(dest="action")

    def add(name, func, help_text):
        sp = sub.add_parser(name, parents=[common], help=help_text)
        sp.set_defaults(func=func)
        return sp

    s = add("status", cmd_status, "what is stored, is passive capture on")
    s.add_argument("--json", action="store_true")
    a = add("add", cmd_add, "store a draft/final pair")
    a.add_argument("--draft", help="file with the AI draft")
    a.add_argument("--final", help="file with the text the user actually sent")
    a.add_argument("--draft-text", dest="draft_text")
    a.add_argument("--final-text", dest="final_text")
    a.add_argument("--genre", default="")
    a.add_argument("--register", default="", choices=[""] + tn.REGISTERS)
    a.add_argument("--ts", help=argparse.SUPPRESS)  # tests: epoch seconds or YYYY-MM-DD
    add("scan", cmd_scan, "turn user edits of files Claude wrote into pairs")
    m = add("mine", cmd_mine, "list proposals (writes nothing)")
    m.add_argument("--json", action="store_true")
    m.add_argument("--all", action="store_true", help="also list candidates below the thresholds")
    ap = add("apply", cmd_apply, "accept proposals and write them to your overlays")
    ap.add_argument("ids", nargs="+")
    rj = add("reject", cmd_reject, "reject proposals (never proposed again)")
    rj.add_argument("ids", nargs="+")
    st = add("stats", cmd_stats, "edit rates and lint acceptance")
    st.add_argument("--json", action="store_true")
    add("forget", cmd_forget, "delete all thai-learn data")
    return p


def main(argv=None) -> int:
    global _DATA_DIR_ARG
    parser = build_parser()
    args = parser.parse_args(list(sys.argv[1:] if argv is None else argv))
    if not getattr(args, "func", None):  # no action: status
        args = parser.parse_args((["--data-dir", args.data_dir] if getattr(args, "data_dir", None) else []) + ["status"])
    _DATA_DIR_ARG = getattr(args, "data_dir", None)
    try:
        return args.func(args)
    finally:
        _DATA_DIR_ARG = None


if __name__ == "__main__":
    tn._setup_stdio()
    sys.exit(main())
