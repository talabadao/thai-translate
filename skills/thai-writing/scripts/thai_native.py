#!/usr/bin/env python3
"""thai-native CLI — helpers for writing natural Thai with AI agents.

Standard library only (Python 3.8+). Subcommands:

  context   Print active config + register preset + core term policies (compact,
            meant to be injected into the model's context).
  terms     Look up term policies for the English/Thai terms found in a text.
  lint      Check Thai text for translationese, AI-isms, register and mechanics issues.
  config    Show or change user/project preferences.
  hook      Entry point for Claude Code hooks (reads hook JSON on stdin).
  check-data  Validate data files (used by CI).
  learn     Learn from the user's edits to AI drafts, locally (implemented in thai_learn.py).
  card / search / examples / prep   Retrieval cards: show by ID, search, genre examples, and the
            pre-translation kit for a source text (implemented in thai_index.py).

Text input: pass text as arguments, `--file PATH`, or pipe via stdin.
"""

from __future__ import annotations

import argparse
import csv
import difflib
import hashlib
import io
import json
import os
import re
import sys
import tempfile
import time
from pathlib import Path

VERSION = "0.3.0"

SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_DIR = SCRIPT_DIR.parent
DATA_DIR = Path(os.environ.get("THAI_NATIVE_DATA_DIR", str(SKILL_DIR / "assets")))

GLOSSARY_FILE = DATA_DIR / "glossary.csv"
SLANG_FILE = DATA_DIR / "slang.csv"
PATTERNS_FILE = DATA_DIR / "patterns.json"
PRESETS_FILE = DATA_DIR / "presets.json"

PROJECT_DIR_NAME = ".thai-native"          # per-repo team settings: config.json + glossary.csv
PROJECT_CONFIG_NAME = "config.json"
USER_GLOSSARY_NAME = "glossary.csv"
LOCAL_PATTERNS_NAME = "patterns.local.json"  # personal lint rules (thai-learn `learn apply` writes them)

_QUIET = False             # set for `context` (skill injection must never write stderr)
_PROJECT_START = None     # --project-dir
_PLUGIN_OPTIONS = {}      # --plugin-option KEY=VALUE (Claude Code userConfig, see load_config)

THAI_RE = re.compile(r"[฀-๿]")
THAI_CHAR_CLASS = "฀-๿"

REGISTERS = ["formal", "business", "team", "casual", "social"]
POLICIES = ["keep_en", "translit", "th_en", "translate"]

CONFIG_SCHEMA = {
    "register": ["auto"] + REGISTERS,
    "particle": ["auto", "krap", "ka", "none"],
    "term_policy": ["auto"] + POLICIES,
    "numerals": ["arabic", "thai"],
    "year": ["auto", "be", "ce"],
    "slang": ["off", "light", "on"],
    "emoji": ["auto", "off", "on"],
    "self_check": ["auto", "lint", "checklist"],
    "file_hook": ["warn", "off"],
    "post_hook": ["off", "warn", "block-once"],
    "prompt_hook": ["auto", "always", "off"],
    "prompt_cards": ["off", "on"],  # prompt hook also pushes retrieval cards (thai_index.py); off = terms only
    "learn": ["off", "on"],   # thai-learn passive capture (thai_learn.py); off by default for privacy
    "stop_hook": ["auto", "off"],  # Stop gate (thai_gate.py): one retry for certain errors in the final reply
    "setup_prompt": ["auto", "off"],  # ask for the main settings once per session until they are set
}

DEFAULTS = {
    "register": "auto",
    "particle": "auto",
    "term_policy": "auto",
    "numerals": "arabic",
    "year": "auto",
    "slang": "off",
    "emoji": "auto",
    "self_check": "auto",
    "file_hook": "warn",
    "post_hook": "off",
    "prompt_hook": "auto",
    "prompt_cards": "off",  # A/B 0.2.0: pushed cards lost 4–11 vs terms-only (docs/DESIGN.md §7)
    "learn": "off",
    "stop_hook": "auto",
    "term_overrides": {},
    "setup_prompt": "auto",
}

GLOSSARY_FIELDS = [
    "term", "aliases", "domain", "tier", "policy", "th", "translit", "th_official",
    "formal_policy", "casual_policy", "usage_th", "avoid", "status", "evidence",
]
GLOSSARY_REQUIRED = ["term", "domain", "policy"]
DOMAINS = ["code", "git", "devops", "qa", "mobile", "agile", "product", "ux", "data", "ai",
           "business", "general", "academic"]
STATUSES = ["stable", "trending", "dated"]
TIERS = ["core", "ext"]

SLANG_FIELDS = ["term", "meaning_th", "kind", "register", "status", "year", "origin",
                "usage_th", "risk", "evidence"]

TEXT_EXTENSIONS = {".md", ".mdx", ".markdown", ".txt", ".rst", ".html", ".htm", ".adoc",
                   ".org", ".tex"}


# --------------------------------------------------------------------------- io helpers

def _setup_stdio() -> None:
    # stdin too: hook payloads and piped text are UTF-8, but on Windows Python decodes
    # pipes with the ANSI code page (cp1252/cp874) unless told otherwise
    for stream, errors in ((sys.stdin, "replace"), (sys.stdout, None), (sys.stderr, None)):
        try:
            if errors:
                stream.reconfigure(encoding="utf-8", errors=errors)  # type: ignore[attr-defined]
            else:
                stream.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
        except Exception:
            pass


def _read_text_input(args) -> str:
    if getattr(args, "file", None):
        return Path(args.file).read_text(encoding="utf-8")
    if getattr(args, "text", None):
        return " ".join(args.text)
    if not sys.stdin.isatty():
        return sys.stdin.read()
    return ""


def thai_chars(text: str) -> int:
    return len(THAI_RE.findall(text))


# --------------------------------------------------------------------------- config

def user_config_dir() -> Path:
    env = os.environ.get("THAI_NATIVE_HOME")
    if env:
        return Path(env).expanduser()
    xdg = os.environ.get("XDG_CONFIG_HOME")
    base = Path(xdg).expanduser() if xdg else Path.home() / ".config"
    return base / "thai-native"


def user_config_path() -> Path:
    return user_config_dir() / "config.json"


def _clean_path_arg(value):
    """Ignore unresolved placeholders like ${CLAUDE_PROJECT_DIR} (outside Claude Code)."""
    if not value or "${" in value:
        return None
    return value


def find_project_dir(start: Path | None = None) -> Path | None:
    """Nearest folder containing .thai-native/ (stops at repo root or home)."""
    begin = start or (_PROJECT_START and Path(_PROJECT_START)) or Path.cwd()
    try:
        cur = Path(begin).resolve()
    except Exception:
        return None
    home = Path.home().resolve()
    for d in [cur] + list(cur.parents):
        if (d / PROJECT_DIR_NAME).is_dir():
            return d / PROJECT_DIR_NAME
        if d == home or (d / ".git").exists():
            break
    return None


def find_project_config(start: Path | None = None) -> Path | None:
    pdir = find_project_dir(start)
    if pdir and (pdir / PROJECT_CONFIG_NAME).is_file():
        return pdir / PROJECT_CONFIG_NAME
    return None


def _load_json(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except FileNotFoundError:
        return {}
    except Exception as exc:  # malformed config should never crash the agent
        if not _QUIET:
            print("[thai-native] warning: cannot read %s: %s" % (path, exc), file=sys.stderr)
        return {}


def _validated(layer: dict, source: str, warnings: list) -> dict:
    out = {}
    for key, value in layer.items():
        if key == "term_overrides":
            if isinstance(value, dict):
                out[key] = value
            continue
        allowed = CONFIG_SCHEMA.get(key)
        if allowed is None:
            continue
        if isinstance(value, str) and value.strip().lower() in allowed:
            out[key] = value.strip().lower()
        elif value not in (None, ""):
            warnings.append("%s: invalid %s=%r (allowed: %s)" % (source, key, value, "|".join(allowed)))
    return out


def load_config(cli_overrides: dict | None = None) -> tuple[dict, dict, list]:
    """Return (config, sources, warnings). Precedence (low→high):
    defaults < plugin userConfig env < user file < project file < CLI flags."""
    warnings: list = []
    cfg = json.loads(json.dumps(DEFAULTS))
    sources = {k: "default" for k in DEFAULTS}

    env_layer = {}
    for key in CONFIG_SCHEMA:
        for name in ("THAI_NATIVE_" + key.upper(), "CLAUDE_PLUGIN_OPTION_" + key.upper(),
                     "CLAUDE_PLUGIN_OPTION_" + key):
            val = os.environ.get(name)
            if val and "${" not in val:  # an unset userConfig option may arrive as a literal placeholder
                env_layer[key] = val
                break
        # userConfig values reach `!` injection lines only as ${user_config.KEY} text, not as
        # CLAUDE_PLUGIN_OPTION_* env; an option the user never set stays a literal placeholder
        val = _PLUGIN_OPTIONS.get(key)
        if key not in env_layer and val and "${" not in val:
            env_layer[key] = val
    layers = [("env", env_layer), ("user", _load_json(user_config_path()))]
    proj = find_project_config()
    if proj:
        layers.append(("project", _load_json(proj)))
    if cli_overrides:
        layers.append(("cli", {k: v for k, v in cli_overrides.items() if v}))

    for name, layer in layers:
        valid = _validated(layer, name, warnings)
        for key, value in valid.items():
            if key == "term_overrides":
                merged = dict(cfg.get("term_overrides") or {})
                merged.update({str(k).lower(): v for k, v in value.items()})
                cfg[key] = merged
            else:
                cfg[key] = value
            sources[key] = name
    return cfg, sources, warnings


# --------------------------------------------------------------------------- data

def load_presets() -> dict:
    return _load_json(PRESETS_FILE)


def _read_csv_rows(path: Path) -> list:
    if not path.is_file():
        return []
    try:
        with path.open(encoding="utf-8", newline="") as fh:
            rows = []
            for row in csv.DictReader(fh):
                row = {k: (v or "").strip() for k, v in row.items() if k}
                if row.get("term"):
                    rows.append(row)
            return rows
    except Exception:
        return []


def load_glossary(path: Path = GLOSSARY_FILE, merge_overlays: bool = True) -> list:
    """Base glossary + user overlay (~/.config/thai-native/glossary.csv)
    + project/team overlay (.thai-native/glossary.csv). Later rows replace earlier ones
    with the same term; overlay rows may leave fields blank to inherit them."""
    rows = _read_csv_rows(path)
    if not merge_overlays:
        return rows
    overlays = [user_config_dir() / USER_GLOSSARY_NAME]
    pdir = find_project_dir()
    if pdir:
        overlays.append(pdir / USER_GLOSSARY_NAME)
    index = {r["term"].lower(): i for i, r in enumerate(rows)}
    for overlay in overlays:
        for row in _read_csv_rows(overlay):
            key = row["term"].lower()
            row.setdefault("tier", "core")
            if key in index:
                merged = dict(rows[index[key]])
                merged.update({k: v for k, v in row.items() if v})
                merged["source"] = str(overlay)
                rows[index[key]] = merged
            else:
                row["source"] = str(overlay)
                index[key] = len(rows)
                rows.append(row)
    return rows


def load_slang(path: Path = SLANG_FILE) -> list:
    return _read_csv_rows(path)


def load_core_patterns() -> list:
    data = _load_json(PATTERNS_FILE)
    return data.get("rules", []) if isinstance(data, dict) else []


def local_patterns_path() -> Path:
    return user_config_dir() / LOCAL_PATTERNS_NAME


def load_local_patterns(core_ids=None) -> list:
    """Personal regex rules from <user config dir>/patterns.local.json (same schema as
    patterns.json). Loosely validated: entries without an id or pattern, with an id that a core
    rule already uses, or with a bad regex are skipped silently (`check-data` reports them)."""
    path = local_patterns_path()
    if not path.is_file():
        return []
    data = _load_json(path)
    rules = data.get("rules") if isinstance(data, dict) else None
    if not isinstance(rules, list):
        return []
    core_ids = set(core_ids or ())
    out = []
    for rule in rules:
        if not isinstance(rule, dict) or rule.get("type", "regex") != "regex":
            continue
        rid, pattern = rule.get("id"), rule.get("pattern")
        if not isinstance(rid, str) or not rid or rid in core_ids or not isinstance(pattern, str) or not pattern:
            continue
        try:
            re.compile(pattern, re.M | (re.I if "i" in str(rule.get("flags", "")) else 0))
        except re.error:
            continue
        rule = dict(rule)
        if rule.get("severity") not in SEVERITY_WEIGHT:
            rule["severity"] = "info"
        if rule.get("category") not in CATEGORIES:
            rule["category"] = "ai-ism"
        rule["source"] = "local"
        core_ids.add(rid)
        out.append(rule)
    return out


def load_patterns() -> list:
    """Core rules + personal rules (patterns.local.json)."""
    core = load_core_patterns()
    return core + load_local_patterns(r.get("id") for r in core)


def _split_multi(value: str) -> list:
    return [v.strip() for v in (value or "").split("|") if v.strip()]


# --------------------------------------------------------------------------- term policy

def register_bucket(register: str) -> str:
    if register in ("formal", "business"):
        return "formal"
    if register in ("casual", "social"):
        return "casual"
    return "team"


def term_bucket(register: str) -> str:
    """Which glossary policy column a register uses. Terms follow the reader, not the document's
    formality: business (email, slides, docs, MoM) is still read by people who say deploy and
    staging, so it uses the team policy; only formal (letters, official documents) switches to
    formal_policy. Readers outside tech get plain Thai through the SKILL rule, not the glossary.
    (0.2.0 bench: business→formal made MoM, postmortems and test plans translate team terms.)"""
    if register == "formal":
        return "formal"
    if register in ("casual", "social"):
        return "casual"
    return "team"


def resolve_term(row: dict, register: str, cfg: dict) -> tuple[str, str]:
    """Return (policy, rendering) for a glossary row under the active register/config."""
    term = row["term"]
    override = (cfg.get("term_overrides") or {}).get(term.lower())
    th = row.get("th", "")
    translit = row.get("translit", "")

    policy = row.get("policy") or "keep_en"
    bucket = term_bucket(register)
    if bucket == "formal" and row.get("formal_policy"):
        policy = row["formal_policy"]
    elif bucket == "casual" and row.get("casual_policy"):
        policy = row["casual_policy"]

    # global term_policy applies to the shared glossary, not to rows a team/user overlay defined
    if cfg.get("term_policy", "auto") != "auto" and not row.get("source"):
        policy = cfg["term_policy"]

    if isinstance(override, str) and override in POLICIES:
        policy = override
    elif isinstance(override, dict):  # hand-edited config: ignore non-string values
        if override.get("policy") in POLICIES:
            policy = override["policy"]
        # register-scoped override, e.g. {"team_policy": "keep_en"} (thai-learn writes these)
        if override.get(bucket + "_policy") in POLICIES:
            policy = override[bucket + "_policy"]
        if isinstance(override.get("th"), str):
            th = override["th"]
        if isinstance(override.get("translit"), str):
            translit = override["translit"]

    # graceful fallbacks when a rendering is missing
    if policy in ("translate", "th_en") and not th:
        policy = "translit" if translit else "keep_en"
    if policy == "translit" and not translit:
        policy = "keep_en"

    if policy == "translate":
        rendering = th
    elif policy == "th_en":
        rendering = "%s (%s)" % (th, term)
    elif policy == "translit":
        rendering = translit
    else:
        rendering = term
    return policy, rendering


def _term_regex(rows: list):
    names = {}
    for row in rows:
        for name in [row["term"]] + _split_multi(row.get("aliases", "")):
            names.setdefault(name.lower(), row)
    if not names:
        return None, {}
    try:
        # + English inflections (pushes, uploading, rolled back) generated on the glossary side,
        # never by stemming the text (docs/research/08 §2.4); BE/PO-style acronyms match in capitals only
        return _index().term_matcher(names)
    except Exception:
        alts = sorted(names, key=len, reverse=True)
        pattern = r"(?<![A-Za-z0-9_\-])(" + "|".join(re.escape(a) for a in alts) + r")(?![A-Za-z0-9_])"
        return re.compile(pattern, re.IGNORECASE), names


def find_terms(text: str, rows: list, include_thai: bool = True) -> list:
    """Terms whose English form, alias, or (include_thai) Thai rendering appears in text."""
    found = []
    seen = set()
    rx, names = _term_regex(rows)
    if rx:
        for m in rx.finditer(text):
            row = names[m.group(1).lower()]
            if row["term"] not in seen:
                seen.add(row["term"])
                found.append(row)
    for row in rows if include_thai else []:
        if row["term"] in seen:
            continue
        for thai in [row.get("th", ""), row.get("translit", "")] + _split_multi(row.get("avoid", "")):
            if thai and len(thai) >= 4 and THAI_RE.search(thai) and thai in text:
                seen.add(row["term"])
                found.append(row)
                break
    return found


# --------------------------------------------------------------------------- context

def cmd_context(args) -> int:
    cfg, sources, warnings = load_config(_cli_cfg(args))
    presets = load_presets()
    register = cfg["register"]
    genre = args.genre
    genre_info = (presets.get("genres") or {}).get(genre or "", {})
    if register == "auto" and genre_info.get("register"):
        register = genre_info["register"]

    parts = ["register=%s" % register, "particle=%s" % cfg["particle"],
             "term_policy=%s" % cfg["term_policy"], "numerals=%s" % cfg["numerals"],
             "year=%s" % cfg["year"], "slang=%s" % cfg["slang"], "emoji=%s" % cfg["emoji"],
             "self_check=%s" % cfg["self_check"]]
    if genre:
        parts.insert(0, "genre=%s" % genre)
    custom = [k for k, v in sources.items() if v != "default"]
    lines = ["[thai-native %s] %s" % (VERSION, " ".join(parts))]
    if custom:
        lines.append("set by user: " + ", ".join("%s(%s)" % (k, sources[k]) for k in custom))
    for w in warnings:
        lines.append("config warning: " + w)

    reg_info = (presets.get("registers") or {}).get(register)
    if reg_info and reg_info.get("brief"):
        lines.append("register %s: %s" % (register, reg_info["brief"]))
    if genre_info.get("brief"):
        lines.append("genre %s: %s" % (genre, genre_info["brief"]))

    rows = load_glossary()
    text = _read_text_input(args) if (args.text or args.file) else ""
    eff_register = register if register in REGISTERS else "team"
    if text:
        chosen = find_terms(text, rows)
        label = "terms in text"
    else:
        chosen = [r for r in rows if r.get("tier") == "core" and r.get("status") != "dated"]
        label = "core terms"
    overrides = cfg.get("term_overrides") or {}
    if overrides:
        extra = [r for r in rows if r["term"].lower() in overrides and r not in chosen]
        chosen = chosen + extra
    if chosen:
        keep, other = [], []
        for r in chosen[: args.limit]:
            policy, rendering = resolve_term(r, eff_register, cfg)
            if policy == "keep_en":
                keep.append(r["term"])
            else:
                other.append("%s→%s" % (r["term"], rendering))
        lines.append("%s (%s):" % (label, eff_register))
        if keep:
            lines.append("  keep English: " + ", ".join(keep))
        if other:
            lines.append("  write as: " + " · ".join(other))
    if rows:
        lines.append("glossary: %d terms · other terms, or formal/business renderings: "
                     "thai_native.py terms --register <register> \"<text>\"" % len(rows))
    print("\n".join(lines))
    return 0


def cmd_terms(args) -> int:
    cfg, _, _ = load_config(_cli_cfg(args))
    register = cfg["register"] if cfg["register"] in REGISTERS else "team"
    rows = load_glossary()
    domain = getattr(args, "domain", None)
    if domain:
        rows = [r for r in rows if r.get("domain") == domain]
    # --domain alone must not wait on stdin (a non-tty stdin that never closes would hang)
    text = _read_text_input(args) if (not domain or getattr(args, "file", None) or getattr(args, "text", None)) else ""
    if not text and not domain:
        print("usage: thai_native.py terms \"text containing terms\"  |  terms --domain DOMAIN", file=sys.stderr)
        return 2
    # --domain without text: the whole domain (core terms first), e.g. before a mobile or QA document
    found = find_terms(text, rows) if text else sorted(rows, key=lambda r: (r.get("tier") != "core", r["term"].lower()))
    if args.json:
        out = []
        for r in found:
            policy, rendering = resolve_term(r, register, cfg)
            out.append({"term": r["term"], "policy": policy, "use": rendering,
                        "avoid": _split_multi(r.get("avoid", "")), "usage": r.get("usage_th", ""),
                        "official": r.get("th_official", "")})
        print(json.dumps({"register": register, "terms": out}, ensure_ascii=False, indent=1))
        return 0
    if not found:
        print("(no glossary terms found — use general rule: keep jargon Thai devs say in English, "
              "translate words with an everyday Thai equivalent)")
        return 0
    print("register=%s" % register)
    for r in found:
        policy, rendering = resolve_term(r, register, cfg)
        extra = []
        if r.get("usage_th"):
            extra.append("e.g. " + r["usage_th"])
        if r.get("th_official") and policy != "translate":
            extra.append("official: " + r["th_official"])
        print("- %s [%s] → %s%s%s" % (
            r["term"], policy, rendering,
            ("  ✗ " + ", ".join(_split_multi(r.get("avoid", "")))) if r.get("avoid") else "",
            ("  · " + " · ".join(extra)) if extra else ""))
    return 0


# --------------------------------------------------------------------------- lint

class Finding(object):
    __slots__ = ("rule", "severity", "category", "line", "excerpt", "message", "fix", "count")

    def __init__(self, rule, severity, category, line, excerpt, message, fix="", count=1):
        self.rule, self.severity, self.category = rule, severity, category
        self.line, self.excerpt, self.message, self.fix, self.count = line, excerpt, message, fix, count

    def as_dict(self):
        return {k: getattr(self, k) for k in self.__slots__}


SEVERITY_WEIGHT = {"error": 3, "warn": 2, "info": 1}
SEVERITY_ORDER = {"error": 0, "warn": 1, "info": 2}


PROSE_FENCE_RX = re.compile(r"^([ \t]*)(```|~~~)[ \t]*(text|txt|plain|plaintext|markdown|md)?[ \t]*\n(.*?)^[ \t]*\2[ \t]*$",
                            re.S | re.M | re.I)


CODE_LINE_RX = re.compile(r"[;{}]|[A-Za-z_]\w*\([^)\n]*\)|^\s*(?:def|class|import|from|const|let|var|function|return|if|for|while)\b"
                          r"|^\s*[A-Za-z_][\w.]*\s*=[^=]", re.M)


def unwrap_prose_fences(text: str) -> str:
    """Drafts are often put in a ```text block so the user can copy them: that block is Thai prose,
    not code. Blank only the fence lines of plain/text/markdown blocks that are mostly Thai and have
    no code-looking line, so the gate and the bench check the draft itself (offsets and line numbers
    are kept). Blocks with a code language tag, little Thai, or code syntax stay masked as code."""
    def unwrap(m):
        body = m.group(4)
        letters = len(re.findall(r"[A-Za-zก-๎]", body))
        if not letters or len(THAI_RE.findall(body)) < 0.4 * letters or CODE_LINE_RX.search(body):
            return m.group(0)
        whole = m.group(0)
        head_len = whole.index("\n") + 1
        tail_start = whole.rstrip("\n").rfind("\n") + 1
        return " " * (head_len - 1) + "\n" + whole[head_len:tail_start] + " " * (len(whole) - tail_start)
    return PROSE_FENCE_RX.sub(unwrap, text or "")


def mask_non_prose(text: str) -> str:
    """Blank out code blocks, inline code, URLs, HTML tags, front matter — keep offsets."""
    def blank(m):
        return re.sub(r"[^\n]", " ", m.group(0))
    text = re.sub(r"\A---\n.*?\n---\n", blank, text, flags=re.S)
    text = re.sub(r"```.*?(```|\Z)", blank, text, flags=re.S)
    text = re.sub(r"~~~.*?(~~~|\Z)", blank, text, flags=re.S)
    text = re.sub(r"`[^`\n]*`", blank, text)  # before <bad>: a quoted `<bad>` must not open a block
    # deliberate bad examples in docs/skills: <bad>…</bad> and "❌ ..." up to end of line.
    # Must run before the generic HTML-tag mask, which would otherwise blank the <bad> tags.
    # (?!<bad>) stops an unclosed <bad> at the next one: no quadratic rescans of the text
    text = re.sub(r"<bad>(?:(?!<bad>).)*?</bad>", blank, text, flags=re.S)
    text = re.sub(r"❌[^\n]*", blank, text)
    text = re.sub(r"https?://\S+", blank, text)
    text = re.sub(r"<[^>\n]{1,200}>", blank, text)
    text = re.sub(r"(?<=\])\([^()\n]*\)", blank, text)  # markdown link targets (no "(" inside: linear)
    return text


def _line_of(text: str, pos: int) -> int:
    return text.count("\n", 0, pos) + 1


def _excerpt(text: str, start: int, end: int, width: int = 18) -> str:
    a = max(0, start - width)
    b = min(len(text), end + width)
    s = text[a:b].replace("\n", " ⏎ ").strip()
    return ("…" if a > 0 else "") + s + ("…" if b < len(text) else "")


def _rule_applies(rule: dict, register: str, genre: str) -> bool:
    regs = rule.get("registers", "*")
    if regs != "*" and register not in regs:
        return False
    skip = rule.get("skip_registers") or []
    if register in skip:
        return False
    genres = rule.get("genres", "*")
    if genres != "*" and genre not in genres:
        return False
    if genre and genre in (rule.get("skip_genres") or []):
        return False
    return True


_NOT_THAI_AFTER = "(?![" + THAI_CHAR_CLASS + "])"
_MALE_RX = re.compile(r"(?:ครับ|คร้าบ)" + _NOT_THAI_AFTER)
_FEMALE_RX = re.compile(r"(?:ค่ะ|คะ)" + _NOT_THAI_AFTER)
# particles in use are attached to a Thai word (ได้ครับ); a free-standing "ครับ" or "ครับ/ค่ะ"
# is usually a mention (docs, persona labels), not the writer's own voice
_MALE_USED_RX = re.compile(r"(?<=[" + THAI_CHAR_CLASS + r"])(?:ครับ|คร้าบ)" + _NOT_THAI_AFTER + r"(?!/)")
_FEMALE_USED_RX = re.compile(r"(?<=[" + THAI_CHAR_CLASS + r"])(?:ค่ะ|คะ)" + _NOT_THAI_AFTER + r"(?!/)")
# heavy (written-register) connectors that LLM Thai puts at the start of almost every sentence
HEAVY_CONNECTORS = ["อย่างไรก็ตาม", "อย่างไรก็ดี", "นอกจากนี้", "นอกจากนั้น", "ยิ่งไปกว่านั้น",
                    "ดังนั้น", "ด้วยเหตุนี้", "เพราะฉะนั้น", "ทั้งนี้", "ในขณะเดียวกัน", "อีกทั้ง",
                    "กล่าวคือ", "ในทางกลับกัน", "อนึ่ง", "ท้ายที่สุด", "เป็นผลให้"]
# a connector in use is followed by content; "อย่างไรก็ตาม / นอกจากนี้" is a list of mentions
_CONNECTOR_RX = re.compile(r"(?:^|(?<=[\s(]))(" + "|".join(
    sorted(HEAVY_CONNECTORS, key=len, reverse=True)) + r")(?=[ \t]*[" + THAI_CHAR_CLASS + r"A-Za-z0-9\"“(\[])", re.M)
_TH_MONTHS = (r"มกราคม|กุมภาพันธ์|มีนาคม|เมษายน|พฤษภาคม|มิถุนายน|กรกฎาคม|สิงหาคม|กันยายน|"
              r"ตุลาคม|พฤศจิกายน|ธันวาคม|"
              r"(?:ม\.ค|ก\.พ|มี\.ค|เม\.ย|พ\.ค|มิ\.ย|ก\.ค|ส\.ค|ก\.ย|ต\.ค|พ\.ย|ธ\.ค)\.")
_YEAR_RX = re.compile(r"(?:ปี|พ\.ศ\.|ค\.ศ\.|" + _TH_MONTHS + r")[ \t]?(\d{4})(?!\d)")
_EMOJI = "[\U0001F300-\U0001FAFF☀-➿⭐⭕]"


def _paragraphs(masked: str):
    """(start, block) for each run of non-blank lines."""
    for m in re.finditer(r"(?:^[ \t]*\S.*(?:\n|\Z))+", masked, re.M):
        yield m.start(), m.group(0)


def _spelling_hits(rule: dict, masked: str) -> list:
    """(start, end, wrong, right) for builtin:spelling_map. Keys are literal strings matched
    longest-first; hits that fall inside a `skip` word (a correct word containing a key, e.g.
    กฏ inside ปรากฏ) are ignored."""
    mapping = rule.get("map") or {}
    if not mapping:
        return []
    keys = sorted(mapping, key=len, reverse=True)
    rx = re.compile("|".join(re.escape(k) for k in keys))
    protected = []
    for word in rule.get("skip") or []:
        start = masked.find(word)
        while start != -1:
            protected.append((start, start + len(word)))
            start = masked.find(word, start + 1)
    out = []
    for m in rx.finditer(masked):
        if any(a <= m.start() and m.end() <= b for a, b in protected):
            continue
        out.append((m.start(), m.end(), m.group(0), mapping[m.group(0)]))
    return out


def _avoid_entries(row: dict, register: str):
    """Usable glossary `avoid` strings for this register. Entries carry optional notes:
    "X (ในแชต)" = avoid only in chat-like registers, "X (ในเอกสาร)" = only in formal/business;
    any other note is a context condition a regex cannot check, so the entry is skipped."""
    for raw in _split_multi(row.get("avoid", "")):
        m = re.match(r"^(.*?)\s*\(([^)]*)\)\s*$", raw)
        if not m:
            yield raw
            continue
        base, note = m.group(1).strip(), m.group(2)
        if re.search(r"แชต|แชท|chat", note, re.I):
            if register_bucket(register) != "formal":
                yield base
        elif "เอกสาร" in note:
            if register_bucket(register) == "formal":
                yield base


def _avoid_is_misspelling(bad: str, row: dict) -> bool:
    """True when a glossary `avoid` entry is a misspelled transliteration of the term
    (ไลบรารี่ for ไลบรารี, คอนฟิค for คอนฟิก). Other avoid entries are wrong only in one sense
    (เลื่อน for "slide", นาที for "minutes") and a regex cannot tell the sense, so they are not
    linted. Entries inside the correct form (คลาว in คลาวด์) or compounds that contain it plus
    another word (ระบบเมตริก) are skipped too."""
    translit = row.get("translit", "")
    if not translit or bad == translit:
        return False
    forms = [f for f in (translit, row.get("th", ""), row.get("th_official", "")) if f]
    if any(bad in f for f in forms):
        return False
    if translit in bad:
        extra = bad.replace(translit, "", 1)
        if len(re.findall(r"[ก-ฮ]", extra)) >= 2 or re.search(r"[ะ-ฺเ-ไ]", extra):
            return False
    return difflib.SequenceMatcher(None, bad, translit).ratio() >= 0.7


_WEEKDAYS = {"จันทร์": 0, "อังคาร": 1, "พุธ": 2, "พฤหัสบดี": 3, "พฤหัส": 3, "ศุกร์": 4, "เสาร์": 5, "อาทิตย์": 6,
             "จ.": 0, "อ.": 1, "พ.": 2, "พฤ.": 3, "ศ.": 4, "ส.": 5, "อา.": 6}
_WEEKDAY_NAMES = ["จันทร์", "อังคาร", "พุธ", "พฤหัสบดี", "ศุกร์", "เสาร์", "อาทิตย์"]
_MONTH_ABBR = ["", "ม.ค.", "ก.พ.", "มี.ค.", "เม.ย.", "พ.ค.", "มิ.ย.", "ก.ค.", "ส.ค.", "ก.ย.", "ต.ค.", "พ.ย.", "ธ.ค."]
_MONTH_FULL = ["", "มกราคม", "กุมภาพันธ์", "มีนาคม", "เมษายน", "พฤษภาคม", "มิถุนายน", "กรกฎาคม", "สิงหาคม",
               "กันยายน", "ตุลาคม", "พฤศจิกายน", "ธันวาคม"]
_MONTHS_TH = {name: i for i, name in enumerate(_MONTH_ABBR) if name}
_MONTHS_TH.update({name: i for i, name in enumerate(_MONTH_FULL) if name})
# full day names may follow วัน; abbreviations (จ. อ. พ. …) need a space then the day number so they
# do not collide with month abbreviations such as พ.ย. or พ.ค.
_WEEKDAY_DATE_RX = re.compile(
    r"(?:วัน)?(จันทร์|อังคาร|พุธ|พฤหัสบดี|พฤหัส|ศุกร์|เสาร์|อาทิตย์|(?<![ก-๙.])(?:อา|พฤ|จ|อ|พ|ศ|ส)\.(?=[ \t]))"
    r"[ \t]*(?:ที่)?[ \t]*(\d{1,2})[ \t]*(" + "|".join(re.escape(m) for m in sorted(_MONTHS_TH, key=len, reverse=True)) +
    r")(?:[ \t]*(\d{4}))?")


def _builtin_checks(name: str, rule: dict, text: str, masked: str, ctx: dict) -> list:
    """Checks that need config/glossary knowledge. Return list of (start, end, message)."""
    hits = []
    cfg = ctx["cfg"]
    if name == "particle_gender":
        particle = cfg.get("particle", "auto")
        not_thai_after = "(?![" + THAI_CHAR_CLASS + "])"
        if particle == "krap":
            rx = re.compile(r"(ค่ะ|คะ)" + not_thai_after)
            wrong = "ค่ะ/คะ"
        elif particle == "ka":
            rx = re.compile(r"(ครับ|คร้าบ)" + not_thai_after)
            wrong = "ครับ"
        else:
            return hits
        for m in rx.finditer(masked):
            hits.append((m.start(), m.end(), "ผู้ใช้ตั้ง particle=%s แต่พบ %s" % (particle, wrong)))
    elif name == "particle_present":
        # speaker notes are spoken, so particles are fine there (references/genres/slides.md)
        notes_rx = re.compile(r"^[ \t>*_-]*(?:\*\*)?(?:Notes?|Speaker notes?|โน้ต(?:ผู้พูด)?|บันทึกผู้พูด|สิ่งที่จะพูด)(?:\*\*)?\s*[:：]", re.I)
        for lm in re.finditer(r"^.*$", masked, re.M):
            if notes_rx.match(lm.group(0)):
                continue
            for m in re.finditer(r"(ครับ|ค่ะ|คะ|จ้า|จ้ะ)(?![" + THAI_CHAR_CLASS + "])", lm.group(0)):
                hits.append((lm.start() + m.start(), lm.start() + m.end(), rule.get("message", "")))
    elif name == "thai_numerals":
        if cfg.get("numerals", "arabic") == "arabic":
            for m in re.finditer(r"[๐-๙]+", masked):
                hits.append((m.start(), m.end(), "ใช้เลขอารบิก (numerals=arabic)"))
    elif name == "glossary_avoid":
        register = ctx["register"]
        # spans already reported by spelling rules (avoid lists often repeat misspellings)
        spelled = set()
        for other in ctx.get("rules") or []:
            if other.get("type") == "builtin:spelling_map" and _rule_applies(other, register, ctx["genre"]):
                spelled.update((s, e) for s, e, _, _ in _spelling_hits(other, masked))
        seen = set()
        for row in ctx["glossary"]:
            policy, rendering = resolve_term(row, register, cfg)
            for bad in _avoid_entries(row, register):
                if len(bad) < 4 or not THAI_RE.search(bad):
                    continue
                if bad == rendering or (rendering and bad in rendering):
                    continue
                if not _avoid_is_misspelling(bad, row):
                    continue
                start = masked.find(bad)
                while start != -1:
                    span = (start, start + len(bad))
                    if span not in spelled and span not in seen:
                        seen.add(span)
                        hits.append((span[0], span[1],
                                     "%s: ใช้ \"%s\" แทน \"%s\"" % (row["term"], rendering, bad)))
                    start = masked.find(bad, start + len(bad))
        hits.sort()
    elif name == "thai_en_spacing":
        # the lookbehind starts the 2nd branch only at the start of a Latin/digit run; without it a
        # long run not followed by Thai (base64, hashes) is rescanned from every position
        rx = re.compile(r"([" + THAI_CHAR_CLASS + r"])([A-Za-z][A-Za-z0-9]*)|(?<![A-Za-z0-9])([A-Za-z0-9]*[A-Za-z])([" + THAI_CHAR_CLASS + r"])")
        for m in rx.finditer(masked):
            seg = m.group(0)
            if "ๆ" in seg:
                continue
            hits.append((m.start(), m.end(), rule.get("message", "")))
    elif name == "particle_mixed":
        # particle=auto: one text should not switch between ครับ and ค่ะ/คะ.
        # Table rows, quotes and ✅ example lines are skipped (they often show both personas).
        if cfg.get("particle", "auto") != "auto":
            return hits
        # one voice per message; long docs (references, guides) show both personas on purpose
        if thai_chars(masked) > int(rule.get("max_thai_chars", 1500)):
            return hits
        male, female = [], []
        for lm in re.finditer(r"^.*$", masked, re.M):
            if re.match(r"[ \t]*(?:\||>)", lm.group(0)) or "✅" in lm.group(0):
                continue
            male += [(lm.start() + m.start(), lm.start() + m.end()) for m in _MALE_USED_RX.finditer(lm.group(0))]
            female += [(lm.start() + m.start(), lm.start() + m.end()) for m in _FEMALE_USED_RX.finditer(lm.group(0))]
        if male and female:
            minority = female if (len(female), female[0]) < (len(male), male[0]) else male
            label = "ค่ะ/คะ" if minority is female else "ครับ"
            for start, end in minority:
                hits.append((start, end, "ใช้ทั้ง ครับ และ ค่ะ/คะ ในข้อความเดียว (พบ %s %d ครั้ง)"
                             % (label, len(minority))))
    elif name == "particle_density":
        # ครับ/ค่ะ closing almost every sentence ("อัปเดตครับ แก้เสร็จแล้วครับ เหลือแอปครับ …").
        # A "sentence end" is a whitespace-delimited chunk ending in a Thai letter; vocatives and
        # greetings (พี่ครับ, สวัสดีครับ) are natural and not counted as particles.
        ends = particles = 0
        first = None
        for lm in re.finditer(r"^.*$", masked, re.M):
            if re.match(r"[ \t]*(?:\||✅)", lm.group(0)):
                continue
            for cm in re.finditer(r"\S+", lm.group(0)):
                chunk = cm.group(0).rstrip(".,!?)\"”'")
                if not chunk or not THAI_RE.match(chunk[-1]):
                    continue
                ends += 1
                pm = re.search(r"(?:ครับ(?:ผม)?|ค่ะ|คะ)$", chunk)
                if not pm or re.match(r"^(?:พี่|น้อง|คุณ)[ก-๙]{0,8}(?:ครับ|ค่ะ|คะ)$|^สวัสดี(?:ครับ|ค่ะ)$", chunk):
                    continue
                particles += 1
                if first is None:
                    base = lm.start() + cm.start()
                    first = (base + pm.start(), base + pm.end())
        min_count = int(rule.get("min_particles", 4))
        ratio = float(rule.get("min_ratio", 0.75))
        if particles >= min_count and ends and particles * 1.0 / ends >= ratio:
            hits.append((first[0], first[1], "ครับ/ค่ะ ปิด %d จาก %d ประโยค" % (particles, ends)))
    elif name == "weekday_date":
        # "วันเสาร์ที่ 1 พ.ย. 2569" when 1 Nov 2569 is a Sunday. Year ≥ 2400 is BE; without a year the
        # date passes if it matches this year or next year. Reported, never fixed: the user may have
        # meant the other day (docs/review/fable-decisions-2026-10-23.md (c)).
        import datetime
        for m in _WEEKDAY_DATE_RX.finditer(masked):
            day_name, d, mon, year = m.group(1), int(m.group(2)), m.group(3), m.group(4)
            want = _WEEKDAYS.get(day_name)
            month = _MONTHS_TH.get(mon)
            if want is None or not month:
                continue
            years = []
            if year:
                y = int(year)
                years = [y - 543 if y >= 2400 else y]
            else:
                today = datetime.date.today()
                years = [today.year, today.year + 1]
            ok, actual = False, None
            for y in years:
                try:
                    wd = datetime.date(y, month, d).weekday()
                except ValueError:
                    continue
                actual = actual if actual is not None else (y, wd)
                if wd == want:
                    ok = True
                    break
            if ok or actual is None:
                continue
            y, wd = actual
            shift = (want - wd) % 7
            alt = datetime.date(y, month, d) + datetime.timedelta(days=shift if shift <= 3 else shift - 7)
            hits.append((m.start(), m.end(), "%s ไม่ตรงปฏิทิน (%d %s คือวัน%s · วัน%sที่ใกล้ที่สุดคือ %d %s)" % (
                m.group(0).strip(), d, mon, _WEEKDAY_NAMES[wd], _WEEKDAY_NAMES[want], alt.day,
                _MONTH_ABBR[alt.month])))
    elif name == "pronoun_gender":
        particle = cfg.get("particle", "auto")
        if particle == "krap":
            rx = re.compile(r"ดิฉัน|(?<!ดิ)ฉัน(?!ท)")
            msg = "ผู้ใช้ตั้ง particle=krap แต่ใช้ ฉัน/ดิฉัน"
        elif particle == "ka":
            rx = re.compile(r"(?<!ทรง)(?<!เส้น)(?<!สระ)(?<!ตัด)(?<!หวี)(?<!ย้อม)(?<!ขน)ผม"
                            r"(?!ร่วง|ยาว|สั้น|หงอก|ขาว|ดำ|เปีย|ม้า|บาง|หยิก|ตรง|เผ้า|แห้ง|มัน)")
            msg = "ผู้ใช้ตั้ง particle=ka แต่ใช้ ผม"
        else:
            return hits
        for m in rx.finditer(masked):
            hits.append((m.start(), m.end(), msg))
    elif name == "format_heavy":
        # chat-style over-formatting: headers in short answers, bold-label bullets,
        # bold everywhere, emoji bullets and "!" in work text
        n = thai_chars(masked)
        if n and n < 600:
            m = re.search(r"^[ \t]{0,3}#{1,6}[ \t]+\S.*$", masked, re.M)
            if m:
                hits.append((m.start(), m.end(), "ข้อความสั้น (%d ตัวอักษรไทย) ไม่ต้องมี header" % n))
        if n and n < 1500:  # message-length text; long docs legitimately use bold step labels
            labels = list(re.finditer(r"^[ \t]*(?:[-*•]|\d+[.)])[ \t]+\*\*[^*\n]{1,40}\*\*", masked, re.M))
            if len(labels) >= 3:
                hits.append((labels[0].start(), labels[0].end(),
                             "bullet นำด้วยป้ายตัวหนา %d ข้อ (inline-header list)" % len(labels)))
            bolds = list(re.finditer(r"\*\*[^*\n]{1,80}\*\*", masked))
            if len(bolds) >= 6 and len(bolds) * 1000.0 / n > 8:
                hits.append((bolds[0].start(), bolds[0].end(), "ตัวหนา %d จุดในข้อความ %d ตัวอักษรไทย"
                             % (len(bolds), n)))
        if ctx["register"] not in ("casual", "social"):
            # ✅ is excluded: docs use "✅ …" lines as the marker for good examples
            emo = list(re.finditer(r"^[ \t]*(?:[-*•][ \t]*)?(?!✅)" + _EMOJI, masked, re.M))
            if len(emo) >= 2:
                hits.append((emo[0].start(), emo[0].end(), "อีโมจินำหน้า bullet/บรรทัด %d จุด" % len(emo)))
            bang = list(re.finditer(r"(?<=[" + THAI_CHAR_CLASS + r"])[ \t]?!", masked))
            if len(bang) >= 2:
                hits.append((bang[0].start(), bang[0].end(), "ใช้ ! %d จุดในงานที่ทำงาน" % len(bang)))
    elif name == "connector_paragraph":
        # ≥2 heavy connectors at sentence start in one paragraph (formal/business: ≥3 or the
        # same one twice), or two paragraphs in a row that both open with one
        formal = register_bucket(ctx["register"]) == "formal"
        prev_open = False
        # table rows are not prose (tables often list connectors side by side)
        prose = re.sub(r"^[ \t]*\|.*$", lambda m: " " * len(m.group(0)), masked, flags=re.M)
        for start, block in _paragraphs(prose):
            found = list(_CONNECTOR_RX.finditer(block))
            words = [m.group(1) for m in found]
            limit_hit = (len(found) >= 3 or len(set(words)) < len(words)) if formal else len(found) >= 2
            if limit_hit:
                m = found[2] if formal and len(found) >= 3 else found[1]
                hits.append((start + m.start(1), start + m.end(1),
                             "คำเชื่อมหนักขึ้นต้นประโยค %d ครั้งในย่อหน้าเดียว (%s)"
                             % (len(found), ", ".join(dict.fromkeys(words)))))
            opens = bool(found) and block.lstrip(" \t-*•>").startswith(found[0].group(1))
            if opens and prev_open and not limit_hit:
                hits.append((start + found[0].start(1), start + found[0].end(1),
                             "ขึ้นต้นย่อหน้าติดกันด้วยคำเชื่อม (%s)" % found[0].group(1)))
            prev_open = opens
    elif name == "year_era":
        be, ce = [], []
        mode = cfg.get("year", "auto")
        for m in _YEAR_RX.finditer(masked):
            # in auto mode an explicit era label (พ.ศ. 2569 / ค.ศ. 2026) is unambiguous
            if mode == "auto" and re.match(r"[พค]\.ศ\.", m.group(0)):
                continue
            year = int(m.group(1))
            if 2400 <= year <= 2699:
                be.append(m)
            elif 1900 <= year <= 2199:
                ce.append(m)
        if mode == "be":
            wrong, msg = ce, "ตั้ง year=be แต่พบปี ค.ศ."
        elif mode == "ce":
            wrong, msg = be, "ตั้ง year=ce แต่พบปี พ.ศ."
        elif be and ce:
            wrong = be if (len(be), be[0].start()) < (len(ce), ce[0].start()) else ce
            msg = "ใช้ทั้ง พ.ศ. และ ค.ศ. ในข้อความเดียว"
        else:
            wrong, msg = [], ""
        for m in wrong:
            hits.append((m.start(1), m.end(1), msg))
    elif name == "spelling_map":
        prefix = rule.get("message", "สะกดผิด")
        for start, end, wrong, right in _spelling_hits(rule, masked):
            hits.append((start, end, "%s: %s → %s" % (prefix, wrong, right)))
    return hits


def lint_text(text: str, cfg: dict, register: str, genre: str = "", rules=None, glossary=None) -> tuple:
    rules = load_patterns() if rules is None else rules
    glossary = load_glossary() if glossary is None else glossary
    masked = mask_non_prose(text)
    n_thai = thai_chars(masked)
    ctx = {"cfg": cfg, "register": register, "genre": genre, "glossary": glossary, "rules": rules}
    findings = []
    for rule in rules:
        if rule.get("disabled"):
            continue
        if not _rule_applies(rule, register, genre):
            continue
        rid = rule.get("id", "?")
        sev = rule.get("severity", "warn")
        cat = rule.get("category", "style")
        hits = []
        rtype = rule.get("type", "regex")
        if rtype == "regex":
            flags = re.M
            if "i" in rule.get("flags", ""):
                flags |= re.I
            try:
                rx = re.compile(rule["pattern"], flags)
            except (re.error, KeyError):
                continue
            for m in rx.finditer(masked):
                if m.end() > m.start():
                    hits.append((m.start(), m.end(), ""))
        elif rtype.startswith("builtin:"):
            hits = _builtin_checks(rtype.split(":", 1)[1], rule, text, masked, ctx)
        if not hits:
            continue

        density = rule.get("max_per_1k")
        min_count = rule.get("min_count", 1)
        if density is not None or min_count > 1:
            per_1k = (len(hits) * 1000.0 / n_thai) if n_thai else float(len(hits))
            if len(hits) < min_count:
                continue
            if density is not None and per_1k <= density:
                continue
            first = hits[0]
            if density is None:
                msg = "%s — พบ %d ครั้ง (เกณฑ์ %d ครั้งขึ้นไป)" % (rule.get("message", rid), len(hits), min_count)
            else:
                msg = "%s — พบ %d ครั้ง (%.1f ต่อ 1,000 ตัวอักษรไทย; เกณฑ์ %s)" % (
                    rule.get("message", rid), len(hits), per_1k, density)
            findings.append(Finding(rid, sev, cat, _line_of(text, first[0]),
                                    _excerpt(text, first[0], first[1]), msg, rule.get("fix", ""),
                                    count=len(hits)))
            continue
        for start, end, custom in hits[: rule.get("max_reports", 5)]:
            findings.append(Finding(rid, sev, cat, _line_of(text, start), _excerpt(text, start, end),
                                    custom or rule.get("message", rid), rule.get("fix", "")))
    findings.sort(key=lambda f: (f.line, SEVERITY_ORDER.get(f.severity, 3)))
    weighted = sum(SEVERITY_WEIGHT.get(f.severity, 1) * f.count for f in findings)
    stats = {
        "thai_chars": n_thai,
        "issues": len(findings),
        "by_severity": {s: sum(1 for f in findings if f.severity == s) for s in SEVERITY_WEIGHT},
        "by_category": {},
        "weighted_per_1k": round(weighted * 1000.0 / n_thai, 2) if n_thai else 0.0,
    }
    for f in findings:
        stats["by_category"][f.category] = stats["by_category"].get(f.category, 0) + f.count
    return findings, stats


def apply_autofix(text: str, rules: list) -> tuple:
    changed = 0
    for rule in rules:
        if rule.get("autofix") and rule.get("type") == "builtin:spelling_map" and not rule.get("disabled"):
            # replace only in prose (code, URLs, ❌ examples stay untouched); offsets are
            # preserved by mask_non_prose, so spans found in the mask apply to the text
            hits = _spelling_hits(rule, mask_non_prose(text))
            for start, end, _, right in reversed(hits):
                text = text[:start] + right + text[end:]
            changed += len(hits)
            continue
        if not rule.get("autofix") or rule.get("type", "regex") != "regex" or "replace" not in rule:
            continue
        try:
            rx = re.compile(rule["pattern"], re.M)
        except re.error:
            continue
        # same as above: match on the masked text so code blocks, inline code and URLs keep
        # their exact bytes (a "ไหมค่ะ" string in a test fixture is data, not prose)
        hits = list(rx.finditer(mask_non_prose(text)))
        for m in reversed(hits):
            if m.end() > m.start():
                text = text[:m.start()] + m.expand(rule["replace"]) + text[m.end():]
                changed += 1
    return text, changed


def format_findings(findings: list, stats: dict, limit: int = 40) -> str:
    if not findings:
        return "thai-native lint: ไม่พบปัญหา (Thai chars %d)" % stats["thai_chars"]
    head = "thai-native lint: %d จุด (error %d, warn %d, info %d) · Thai chars %d · score %.1f/1k" % (
        stats["issues"], stats["by_severity"]["error"], stats["by_severity"]["warn"],
        stats["by_severity"]["info"], stats["thai_chars"], stats["weighted_per_1k"])
    out = [head]
    for f in findings[:limit]:
        line = "L%-4d %-5s %s %s  «%s»" % (f.line, f.severity, f.rule, f.message, f.excerpt)
        if f.fix:
            line += "  → " + f.fix
        out.append(line)
    if len(findings) > limit:
        out.append("… อีก %d จุด" % (len(findings) - limit))
    return "\n".join(out)


def _effective_register(cfg: dict, genre: str) -> str:
    reg = cfg.get("register", "auto")
    if reg in REGISTERS:
        return reg
    presets = load_presets()
    g = (presets.get("genres") or {}).get(genre or "", {})
    return g.get("register", "team")


def cmd_lint(args) -> int:
    cfg, _, _ = load_config(_cli_cfg(args))
    text = _read_text_input(args)
    if not text.strip():
        print("usage: thai_native.py lint [--register R] [--genre G] (--file F | text | stdin)", file=sys.stderr)
        return 2
    register = _effective_register(cfg, args.genre)
    rules = load_patterns()
    if args.fix:
        fixed, n = apply_autofix(text, rules)
        if args.file and args.write:
            # keep the file's line endings: write_text() would turn LF into CRLF on Windows,
            # and read_text() already turned CRLF into LF everywhere
            with open(args.file, encoding="utf-8", newline="") as fh:
                crlf = "\r\n" in fh.read()
            with open(args.file, "w", encoding="utf-8", newline="") as fh:
                fh.write(fixed.replace("\n", "\r\n") if crlf else fixed)
            print("autofix: %d replacements written to %s" % (n, args.file))
        else:
            sys.stdout.write(fixed)
        return 0
    findings, stats = lint_text(text, cfg, register, args.genre or "", rules=rules)
    if args.json:
        print(json.dumps({"register": register, "genre": args.genre or "", "stats": stats,
                          "findings": [f.as_dict() for f in findings]}, ensure_ascii=False, indent=1))
    else:
        print(format_findings(findings, stats, limit=args.limit))
    if args.strict and any(f.severity in ("error", "warn") for f in findings):
        return 1
    return 0


# --------------------------------------------------------------------------- config cmd

def set_term_override(data: dict, term: str, policy: str, rendering: str = "", bucket: str = "") -> dict:
    """Add a per-term override to a config dict (used by `config set term` and `learn apply`).
    With bucket (formal/team/casual) only that register group changes: {"team_policy": ...}."""
    overrides = data.get("term_overrides") or {}
    key = term.lower()
    if bucket:
        old = overrides.get(key)
        entry = dict(old) if isinstance(old, dict) else ({"policy": old} if isinstance(old, str) and old else {})
        entry[bucket + "_policy"] = policy
    else:
        entry = {"policy": policy}
    if rendering:
        entry["translit" if policy == "translit" else "th"] = rendering
    overrides[key] = entry if (len(entry) > 1 or bucket) else policy
    data["term_overrides"] = overrides
    return data


def save_config_file(target: Path, data: dict) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def cmd_config(args) -> int:
    target = find_project_config() if args.project else user_config_path()
    if args.project and target is None:
        base = Path(_PROJECT_START) if _PROJECT_START else Path.cwd()
        target = base / PROJECT_DIR_NAME / PROJECT_CONFIG_NAME
    if args.action in (None, "show"):
        cfg, sources, warnings = load_config()
        print("user config:    %s%s" % (user_config_path(), "" if user_config_path().is_file() else " (not created)"))
        proj = find_project_config()
        print("project config: %s" % (proj or "(none — create with: config set KEY VALUE --project)"))
        for key in DEFAULTS:
            val = cfg[key]
            if key == "term_overrides":
                val = json.dumps(val, ensure_ascii=False) if val else "{}"
            allowed = CONFIG_SCHEMA.get(key)
            print("  %-13s = %-12s [%s]%s" % (key, val, sources[key],
                                              ("  options: " + "|".join(allowed)) if allowed else ""))
        for w in warnings:
            print("warning: " + w)
        return 0
    data = _load_json(target) if target.is_file() else {}
    if args.action == "set" and args.key and "=" in args.key:   # config set particle=krap register=auto …
        pairs = [x for x in [args.key, args.value] + list(getattr(args, "more", None) or []) if x]
        for pair in pairs:
            key, _, value = pair.partition("=")
            allowed = CONFIG_SCHEMA.get(key)
            if not allowed or value not in allowed:
                print("invalid %r (keys and options: %s)" % (pair, "; ".join(
                    "%s=%s" % (k, "|".join(v)) for k, v in CONFIG_SCHEMA.items())), file=sys.stderr)
                return 2
            data[key] = value
    elif args.action == "set":
        if not args.key or args.value is None:
            print("usage: config set KEY VALUE [--project] · or: config set KEY=VALUE KEY=VALUE …", file=sys.stderr)
            return 2
        key = args.key
        if key == "term":  # config set term deploy th_en
            parts = args.value.split()
            if len(parts) < 2 or parts[1] not in POLICIES:
                print("usage: config set term \"<term> <%s> [thai rendering]\"" % "|".join(POLICIES), file=sys.stderr)
                return 2
            set_term_override(data, parts[0], parts[1], " ".join(parts[2:]))
        else:
            allowed = CONFIG_SCHEMA.get(key)
            if not allowed:
                print("unknown key %r. keys: %s, term" % (key, ", ".join(CONFIG_SCHEMA)), file=sys.stderr)
                return 2
            if args.value not in allowed:
                print("invalid value %r for %s (options: %s)" % (args.value, key, "|".join(allowed)), file=sys.stderr)
                return 2
            data[key] = args.value
    elif args.action == "unset":
        if args.key == "term" and args.value:
            (data.get("term_overrides") or {}).pop(args.value.lower(), None)
        elif args.key:
            data.pop(args.key, None)
    elif args.action == "reset":
        data = {}
    save_config_file(target, data)
    print("saved %s" % target)
    print(json.dumps(data, ensure_ascii=False))
    return 0


# --------------------------------------------------------------------------- hooks

def _hook_texts(payload: dict) -> list:
    tool_input = payload.get("tool_input") or {}
    texts = []
    for key in ("content", "new_string", "new_str", "text", "body", "comment", "message",
                "description", "markdown", "summary"):
        val = tool_input.get(key)
        if isinstance(val, str):
            texts.append(val)
    for edit in tool_input.get("edits") or []:
        if isinstance(edit, dict) and isinstance(edit.get("new_string"), str):
            texts.append(edit["new_string"])
    if not texts:
        def walk(obj):
            if isinstance(obj, str):
                texts.append(obj)
            elif isinstance(obj, dict):
                for v in obj.values():
                    walk(v)
            elif isinstance(obj, list):
                for v in obj:
                    walk(v)
        walk(tool_input)
    return [t for t in texts if thai_chars(t) >= 40]


def _hook_genre(tool_input: dict) -> str:
    """Genre from the target file path only (never from the content: a doc that merely
    mentions "slide" must not be linted as slides)."""
    path = tool_input.get("file_path") or tool_input.get("path") or ""
    if not isinstance(path, str) or not path:
        return ""
    if re.search(r"slide|deck|สไลด์|\.pptx?\b", path, re.I):
        return "slides"
    return ""


def _seen_before(digest: str) -> bool:
    # per-user plugin data dir (set for hooks); the shared temp dir only as a fallback
    data_dir = _clean_path_arg(os.environ.get("CLAUDE_PLUGIN_DATA"))
    state = Path(data_dir or tempfile.gettempdir()) / "thai-native-hook-seen.txt"
    try:
        seen = state.read_text(encoding="utf-8").split() if state.is_file() else []
    except Exception:
        seen = []
    if digest in seen:
        return True
    try:
        state.parent.mkdir(parents=True, exist_ok=True)
        # keep the file small: only the most recent digests matter for "block once"
        state.write_text("\n".join(seen[-199:] + [digest]) + "\n", encoding="utf-8")
    except Exception:
        pass
    return False


PROMPT_TRIGGER_RX = re.compile(r"[\u0E00-\u0E7F]|\bthai\b", re.I)
PROMPT_HOOK_MAX_TERMS = 40
# everyday words whose sense depends on context (pagination vs UI page, UX copy vs copy-paste,
# people vs resources, software client vs customer, git tag vs tagging a person): a one-line hint
# misleads more than it helps (bench 0.2.0, jira-blocked: "page→หน้า" became "เลขหน้า" for
# page-based pagination; long bench 0.2.2: "client timeout" became "timeout ฝั่งลูกค้า" and
# "git tag" turned into แท็ก in some lines and tag in others)
PROMPT_HOOK_SKIP_TERMS = {"page", "copy", "resource", "client", "tag"}
# a long message (a document to translate, notes to write up) mentions each term many times;
# in the long bench most term complaints were one term written two ways in one document
PROMPT_LONG_CHARS = 1500
TECH_DOMAINS = {"code", "git", "devops", "qa", "mobile", "agile", "product", "ux", "data", "ai"}


def prompt_term_note(prompt: str, cfg: dict) -> str:
    """Compact note on how the glossary writes the tech terms found in a user prompt ('' if none).
    Phrased as information (hook output), not as an instruction. Lists only the renderings of the
    effective register: formal renderings pushed here leaked into team and business documents
    (bench 0.2.0: 21 of 90 plugin answers used them, and the judges flagged every one)."""
    mode = cfg.get("prompt_hook", "auto")
    if mode == "off" or not isinstance(prompt, str) or not prompt.strip():
        return ""
    if mode == "auto" and not PROMPT_TRIGGER_RX.search(prompt):
        return ""
    rows = [r for r in load_glossary() if r.get("status") != "dated"]
    found = [r for r in find_terms(prompt[:50000], rows, include_thai=False)
             if r["term"].lower() not in PROMPT_HOOK_SKIP_TERMS][:PROMPT_HOOK_MAX_TERMS]
    if not found:
        return ""
    reg = cfg.get("register", "auto")
    base_reg = reg if reg in REGISTERS else "team"
    keep, write = [], []
    for r in found:
        policy, rendering = resolve_term(r, base_reg, cfg)
        if policy == "keep_en":
            keep.append(r["term"])
        else:
            write.append("%s→%s" % (r["term"], rendering))
    # the model used to tell the user it had (not) followed "the term list the system attached"
    parts = ["thai-native glossary, terms in this message (%s register; for you, never mention it in the reply):"
             % base_reg]
    if keep:
        parts.append("keep English: " + ", ".join(keep))
    if write:
        parts.append("write as: " + " · ".join(write))
    if base_reg != "formal":
        parts.append("formal letter or official document only: thai_native.py terms --register formal \"<text>\"")
    if any(r.get("domain") in TECH_DOMAINS for r in found):   # the reader line is about tech jargon only
        parts.append("readers outside tech (app users, sales, marketing; executives only if the user says so): "
                     "everyday Thai, no English in brackets. Tech-company heads, directors and client IT teams "
                     "read the terms above")
    if len(prompt) >= PROMPT_LONG_CHARS:
        parts.append("long text: write each term one way from start to end (English or the rendering above, not both)")
    return "\n".join(parts)


# --------------------------------------------------------------------------- retrieval cards
# Cards, search and the prompt router live in thai_index.py (same folder), imported lazily:
# a problem there must never break context, lint or a hook.

PROMPT_HOOK_MAX_CHARS = 4000  # whole prompt-hook output, terms + cards (Claude Code's cap is 10,000)


def _index():
    sys.modules.setdefault("thai_native", sys.modules[__name__])  # one shared module when run as a script
    if str(SCRIPT_DIR) not in sys.path:
        sys.path.insert(0, str(SCRIPT_DIR))
    import thai_index
    thai_index.TN = sys.modules["thai_native"]
    return thai_index


def _cards_note(name: str, *args) -> str:
    """thai_index note builder by name ('' on any error: hooks must never fail)."""
    try:
        return getattr(_index(), name)(*args) or ""
    except Exception:
        return ""


# settings the plugin asks for on first use (also the plugin's userConfig): until each one is set by the
# user (userConfig, user or project file, env), the prompt hook asks Claude to ask for them first
SETUP_KEYS = ("particle", "register", "term_policy", "file_hook")
SETUP_QUESTIONS = {
    "particle": "particle (คำลงท้ายของคุณ): ครับ = krap · ค่ะ = ka · ไม่ใช้ = none · ดูจากข้อความแต่ละครั้ง = auto",
    "register": "register (ระดับภาษาเริ่มต้น): เลือกตามงาน (แนะนำ) = auto · ทางการ = formal · "
                "งานลูกค้าและผู้บริหาร = business · ในทีม = team · กันเอง = casual · โพสต์โซเชียล = social",
    "term_policy": "term_policy (ศัพท์อังกฤษ): ตามคลังคำทีละคำ (แนะนำ) = auto · คงอังกฤษ = keep_en · "
                   "ทับศัพท์ = translit · ไทย (อังกฤษ) = th_en · แปลไทย = translate",
    "file_hook": "file_hook (ตรวจภาษาไทยในไฟล์ที่ Claude เขียน): ตรวจและเตือน (แนะนำ) = warn · ไม่ตรวจ = off",
}


def setup_missing(cfg: dict, sources: dict) -> list:
    if cfg.get("setup_prompt") == "off" or cfg.get("prompt_hook") == "off":
        return []
    return [k for k in SETUP_KEYS if sources.get(k, "default") == "default"]


def _setup_asked(session_id) -> bool:
    """True if this session was already asked (asks once per session; a fresh session asks again)."""
    if not session_id:
        return False
    data_dir = _clean_path_arg(os.environ.get("CLAUDE_PLUGIN_DATA"))
    state = Path(data_dir or tempfile.gettempdir()) / "thai-native-setup-asked.txt"
    digest = hashlib.sha1(str(session_id).encode("utf-8")).hexdigest()[:16]
    try:
        seen = state.read_text(encoding="utf-8").split() if state.is_file() else []
    except Exception:
        seen = []
    if digest in seen:
        return True
    try:
        state.parent.mkdir(parents=True, exist_ok=True)
        state.write_text("\n".join(seen[-199:] + [digest]) + "\n", encoding="utf-8")
    except Exception:
        pass
    return False


def setup_note(prompt: str, cfg: dict, sources: dict, session_id=None) -> str:
    """Instruction to ask for unset settings before a Thai task ('' when set up, off, or asked already)."""
    if not isinstance(prompt, str) or not PROMPT_TRIGGER_RX.search(prompt):
        return ""
    missing = setup_missing(cfg, sources)
    if not missing or _setup_asked(session_id):
        return ""
    script = Path(__file__).resolve()
    example = " ".join("%s=<%s>" % (k, "|".join(CONFIG_SCHEMA[k])) for k in missing)
    return "\n".join(
        ["thai-native is installed but not set up (not set: %s). Before this task, ask the user these "
         "questions together (AskUserQuestion if available, otherwise one short Thai message; show the Thai "
         "labels, not the values), save the answers with one command, then do the task:" % ", ".join(missing)]
        + ["- " + SETUP_QUESTIONS[k] for k in missing]
        + ['save: python3 "%s" config set %s' % (script, example),
           "If the user skips or says to use defaults, save the recommended values; a setting the user already "
           "stated (ผมใช้ครับ) is saved without asking. Saved settings are never asked again; "
           "to stop asking: config set setup_prompt=off"])


def cmd_hook(args) -> int:
    try:
        payload = json.loads(sys.stdin.read() or "{}")
    except Exception:
        return 0
    cfg, sources, _ = load_config()
    event = args.event
    if event == "post" and cfg.get("learn") == "on":
        _learn_capture(payload)  # thai-learn snapshot; silent, never fails, independent of file_hook
    elif event == "post":
        _learn_prune_if_stale()  # learn turned off: old copies still expire after 30 days
    if event == "stop":  # certain errors (ครับ/ค่ะ with a slash, misspelled particles) in the final reply
        try:
            if str(SCRIPT_DIR) not in sys.path:
                sys.path.insert(0, str(SCRIPT_DIR))
            import thai_gate
            out = thai_gate.stop_gate(payload, cfg, sys.modules[__name__])
        except Exception:
            out = None
        if out:
            print(json.dumps(out, ensure_ascii=False))
        return 0
    if event == "session-start":  # compaction drops the cards pushed so far: let them come again
        if payload.get("source", "compact") == "compact":
            _cards_note("forget_session", payload.get("session_id"))
        return 0
    if event == "prompt":
        prompt = payload.get("prompt") or ""
        # nobody can answer when permissions never prompt (dontAsk: `claude plugin eval`, locked-down runs)
        unattended = (payload.get("permission_mode") == "dontAsk"
                      or os.environ.get("CLAUDE_CODE_EVAL_CONFINED") == "1")
        setup = "" if unattended else setup_note(prompt, cfg, sources, payload.get("session_id"))
        note = prompt_term_note(prompt, cfg)
        cards = _cards_note("prompt_cards_note", prompt, cfg, payload.get("session_id"),
                            PROMPT_HOOK_MAX_CHARS - len(note) - len(setup) - 2)
        note = "\n".join(x for x in (setup, note, cards) if x)
        if note:
            out = {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": note}}
            print(json.dumps(out, ensure_ascii=False))
        return 0
    mode = cfg.get("file_hook") if event == "post" else cfg.get("post_hook")
    if mode == "off":
        return 0
    tool_input = payload.get("tool_input") or {}
    if event == "post":
        path = tool_input.get("file_path") or tool_input.get("path") or ""
        if Path(path).suffix.lower() not in TEXT_EXTENSIONS:
            return 0
    texts = _hook_texts(payload)
    if not texts:
        return 0
    genre = _hook_genre(tool_input)
    register = _effective_register(cfg, genre)
    findings, stats = [], None
    for t in texts:
        f, s = lint_text(t, cfg, register, genre)
        findings.extend(f)
        stats = s if stats is None else stats
    serious = [f for f in findings if f.severity in ("error", "warn")]
    if not serious:
        return 0
    report = "\n".join("- %s %s «%s»%s" % (f.rule, f.message, f.excerpt, (" → " + f.fix) if f.fix else "")
                       for f in serious[:12])
    note = ("thai-native lint พบ %d จุดในข้อความภาษาไทย (register=%s). แก้ถ้าเห็นด้วย "
            "ถ้าเป็นข้อยกเว้นที่ตั้งใจ (เช่น quote ต้นฉบับ) ข้ามได้:\n%s") % (len(serious), register, report)
    cards = _cards_note("lint_cards_note", serious)  # ❌/✅ of up to 3 flagged rules
    if cards:
        note += "\n" + cards
    if event == "post":
        out = {"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": note}}
        print(json.dumps(out, ensure_ascii=False))
        return 0
    # pre: text is about to be posted somewhere (Jira/Slack/…)
    if mode == "block-once":
        digest = hashlib.sha1("\n".join(texts).encode("utf-8")).hexdigest()
        worth_blocking = any(f.severity == "error" for f in serious) or len(serious) >= 3
        if worth_blocking and not _seen_before(digest):
            out = {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                          "permissionDecisionReason": note +
                                          "\n(แก้แล้วเรียก tool ใหม่ได้เลย ถ้าส่งข้อความเดิมซ้ำ hook จะปล่อยผ่าน)"}}
            print(json.dumps(out, ensure_ascii=False))
            return 0
    out = {"hookSpecificOutput": {"hookEventName": "PreToolUse", "additionalContext": note}}
    print(json.dumps(out, ensure_ascii=False))
    return 0


# --------------------------------------------------------------------------- thai-learn bridge
# The learning loop lives in thai_learn.py (same folder). It is imported lazily, so a problem
# there can never break context/lint/hook.

def _learn_module():
    # thai_learn imports this module by name; when this file runs as a script it is __main__,
    # so register it as thai_native first: both then share one module (config state, --project-dir)
    sys.modules.setdefault("thai_native", sys.modules[__name__])
    if str(SCRIPT_DIR) not in sys.path:
        sys.path.insert(0, str(SCRIPT_DIR))
    import thai_learn
    return thai_learn


def _learn_capture(payload: dict) -> None:
    """learn=on: snapshot the text file Claude just wrote. Must never raise or print: the hook's
    stdout is parsed as hook JSON."""
    try:
        from contextlib import redirect_stdout
        with redirect_stdout(io.StringIO()):
            _learn_module().capture_from_hook(payload)
    except Exception:
        pass


def _learn_prune_if_stale() -> None:
    """Prune thai-learn data that outlived its TTL while capture is off. Cheap when there is none
    (one stat); at most once a day otherwise. Never raises or prints."""
    try:
        base = _clean_path_arg(os.environ.get("CLAUDE_PLUGIN_DATA"))
        root = (Path(base).expanduser() if base else user_config_dir()) / "learn"
        if not root.is_dir():
            return
        stamp = root / ".last-prune"
        if stamp.is_file() and time.time() - stamp.stat().st_mtime < 86400:
            return
        from contextlib import redirect_stdout
        with redirect_stdout(io.StringIO()):
            _learn_module().prune()
        stamp.write_text("", encoding="utf-8")
    except Exception:
        pass


def cmd_learn(args) -> int:
    argv = list(getattr(args, "learn_args", None) or [])
    if getattr(args, "learn_data_dir", None):
        argv = ["--data-dir", args.learn_data_dir] + argv
    return _learn_module().main(argv)


# --------------------------------------------------------------------------- data validation

CATEGORIES = ["translationese", "ai-ism", "connector", "register", "terminology", "mechanics", "spelling"]


def _check_builtin_rule(rule: dict) -> list:
    """Validate a builtin rule: spelling maps must not hit correct words, and optional
    examples (run with DEFAULTS + `examples_cfg`) must behave like regex examples."""
    errors = []
    rid = rule.get("id")
    name = rule.get("type", "").split(":", 1)[1]
    if name == "spelling_map":
        mapping = rule.get("map")
        if not isinstance(mapping, dict) or not mapping:
            return ["patterns.json %s: spelling_map needs a non-empty map" % rid]
        skip = rule.get("skip") or []
        for wrong, right in mapping.items():
            if wrong == right:
                errors.append("patterns.json %s: map %r maps to itself" % (rid, wrong))
            for correct in mapping.values():
                if wrong in correct and not any(wrong in s and s in correct for s in skip):
                    errors.append("patterns.json %s: key %r occurs inside correct form %r (add it to skip)"
                                  % (rid, wrong, correct))
    ex = rule.get("examples") or {}
    if not ex:
        return errors
    cfg = dict(DEFAULTS)
    cfg.update(rule.get("examples_cfg") or {})
    regs = rule.get("registers", "*")
    register = rule.get("examples_register") or (regs[0] if isinstance(regs, list) and regs else "team")
    genres = rule.get("genres", "*")
    genre = genres[0] if isinstance(genres, list) and genres else ""
    ctx = {"cfg": cfg, "register": register, "genre": genre, "glossary": [], "rules": []}
    for bad in ex.get("bad", []):
        if not _builtin_checks(name, rule, bad, mask_non_prose(bad), ctx):
            errors.append("patterns.json %s: bad example not matched: %s" % (rid, bad))
    for good in ex.get("good", []):
        if _builtin_checks(name, rule, good, mask_non_prose(good), ctx):
            errors.append("patterns.json %s: good example matched (false positive): %s" % (rid, good))
    return errors


def cmd_check_data(args) -> int:
    errors = []
    # glossary
    if GLOSSARY_FILE.is_file():
        with GLOSSARY_FILE.open(encoding="utf-8", newline="") as fh:
            reader = csv.DictReader(fh)
            header = reader.fieldnames or []
            if header != GLOSSARY_FIELDS:
                errors.append("glossary.csv header mismatch: %s" % header)
            seen = {}
            for i, row in enumerate(reader, start=2):
                row = {k: (v or "").strip() for k, v in row.items() if k}
                for f in GLOSSARY_REQUIRED:
                    if not row.get(f):
                        errors.append("glossary.csv:%d missing %s" % (i, f))
                for f in ("policy", "formal_policy", "casual_policy"):
                    if row.get(f) and row[f] not in POLICIES:
                        errors.append("glossary.csv:%d bad %s=%r" % (i, f, row[f]))
                if row.get("domain") and row["domain"] not in DOMAINS:
                    errors.append("glossary.csv:%d bad domain=%r" % (i, row["domain"]))
                if row.get("status") and row["status"] not in STATUSES:
                    errors.append("glossary.csv:%d bad status=%r" % (i, row["status"]))
                if row.get("tier") and row["tier"] not in TIERS:
                    errors.append("glossary.csv:%d bad tier=%r" % (i, row["tier"]))
                pol = [row.get("policy"), row.get("formal_policy"), row.get("casual_policy")]
                if ("translate" in pol or "th_en" in pol) and not row.get("th"):
                    errors.append("glossary.csv:%d %s uses translate/th_en but th is empty" % (i, row.get("term")))
                if "translit" in pol and not row.get("translit"):
                    errors.append("glossary.csv:%d %s uses translit but translit is empty" % (i, row.get("term")))
                for name in [row.get("term", "")] + _split_multi(row.get("aliases", "")):
                    key = name.lower()
                    if key in seen:
                        errors.append("glossary.csv:%d duplicate term/alias %r (also line %d)" % (i, name, seen[key]))
                    seen[key] = i
    else:
        errors.append("missing %s" % GLOSSARY_FILE)
    # slang
    if SLANG_FILE.is_file():
        with SLANG_FILE.open(encoding="utf-8", newline="") as fh:
            reader = csv.DictReader(fh)
            if (reader.fieldnames or []) != SLANG_FIELDS:
                errors.append("slang.csv header mismatch: %s" % reader.fieldnames)
            seen = set()
            for i, row in enumerate(reader, start=2):
                row = {k: (v or "").strip() for k, v in row.items() if k}
                if row.get("term") in seen:
                    errors.append("slang.csv:%d duplicate %r" % (i, row.get("term")))
                seen.add(row.get("term"))
                if row.get("status") not in STATUSES:
                    errors.append("slang.csv:%d bad status %r" % (i, row.get("status")))
                if row.get("risk") not in ("none", "caution", "blocked"):
                    errors.append("slang.csv:%d bad risk %r" % (i, row.get("risk")))
    # patterns (core; personal rules in patterns.local.json are checked below)
    rules = load_core_patterns()
    ids = set()
    for rule in rules:
        rid = rule.get("id")
        if not rid or rid in ids:
            errors.append("patterns.json duplicate/missing id %r" % rid)
        ids.add(rid)
        for f in ("severity", "category", "message"):
            if not rule.get(f):
                errors.append("patterns.json %s missing %s" % (rid, f))
        if rule.get("severity") not in SEVERITY_WEIGHT:
            errors.append("patterns.json %s bad severity" % rid)
        if rule.get("category") not in CATEGORIES:
            errors.append("patterns.json %s bad category %r (allowed: %s)" % (rid, rule.get("category"), ", ".join(CATEGORIES)))
        rtype = rule.get("type", "regex")
        if rtype.startswith("builtin:"):
            errors.extend(_check_builtin_rule(rule))
        if rtype == "regex":
            try:
                rx = re.compile(rule.get("pattern", ""), re.M)
            except re.error as exc:
                errors.append("patterns.json %s bad regex: %s" % (rid, exc))
                continue
            ex = rule.get("examples") or {}
            for bad in ex.get("bad", []):
                if not rx.search(mask_non_prose(bad)):
                    errors.append("patterns.json %s: bad example not matched: %s" % (rid, bad))
            for good in ex.get("good", []):
                if rx.search(mask_non_prose(good)):
                    errors.append("patterns.json %s: good example matched (false positive): %s" % (rid, good))
    # presets
    presets = load_presets()
    for name in REGISTERS:
        if name not in (presets.get("registers") or {}):
            errors.append("presets.json missing register %s" % name)
    for gname, g in (presets.get("genres") or {}).items():
        if g.get("register") not in REGISTERS:
            errors.append("presets.json genre %s has bad register" % gname)
    local_errors, n_local = _check_local_patterns(ids)
    errors.extend(local_errors)
    if errors:
        print("\n".join(errors))
        print("check-data: %d problem(s)" % len(errors))
        return 1
    print("check-data: OK (%d glossary terms, %d slang, %d rules%s)" % (
        len(load_glossary()), len(load_slang()), len(rules),
        (" + %d local in %s" % (n_local, local_patterns_path())) if n_local else ""))
    return 0


def _check_local_patterns(core_ids: set) -> tuple:
    """Validate <user config dir>/patterns.local.json when present: (errors, rule count)."""
    path = local_patterns_path()
    if not path.is_file():
        return [], 0
    label = LOCAL_PATTERNS_NAME
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        return ["%s: cannot parse %s: %s" % (label, path, exc)], 0
    rules = data.get("rules") if isinstance(data, dict) else None
    if not isinstance(rules, list):
        return ["%s: expected {\"rules\": [...]} in %s" % (label, path)], 0
    errors, ids = [], set()
    for rule in rules:
        if not isinstance(rule, dict):
            errors.append("%s: rule is not an object: %r" % (label, rule))
            continue
        rid = rule.get("id")
        if not rid or rid in ids or rid in core_ids:
            errors.append("%s duplicate/missing id %r (ids must differ from core rules)" % (label, rid))
        ids.add(rid)
        for f in ("severity", "category", "message", "pattern"):
            if not rule.get(f):
                errors.append("%s %s missing %s" % (label, rid, f))
        if rule.get("severity") and rule["severity"] not in SEVERITY_WEIGHT:
            errors.append("%s %s bad severity" % (label, rid))
        if rule.get("category") and rule["category"] not in CATEGORIES:
            errors.append("%s %s bad category %r" % (label, rid, rule["category"]))
        if rule.get("type", "regex") != "regex":
            errors.append("%s %s: only regex rules are supported" % (label, rid))
            continue
        try:
            rx = re.compile(rule.get("pattern") or "", re.M | (re.I if "i" in str(rule.get("flags", "")) else 0))
        except re.error as exc:
            errors.append("%s %s bad regex: %s" % (label, rid, exc))
            continue
        ex = rule.get("examples") or {}
        for bad in ex.get("bad", []):
            if not rx.search(mask_non_prose(bad)):
                errors.append("%s %s: bad example not matched: %s" % (label, rid, bad))
        for good in ex.get("good", []):
            if rx.search(mask_non_prose(good)):
                errors.append("%s %s: good example matched (false positive): %s" % (label, rid, good))
    return errors, len(rules)


# --------------------------------------------------------------------------- cli

def _cli_cfg(args) -> dict:
    out = {}
    for key in ("register", "particle", "term_policy", "numerals"):
        val = getattr(args, key, None)
        if val:
            out[key] = val
    return out


def _add_common(p, text=True):
    p.add_argument("--register", choices=["auto"] + REGISTERS)
    p.add_argument("--particle", choices=CONFIG_SCHEMA["particle"])
    p.add_argument("--term-policy", dest="term_policy", choices=CONFIG_SCHEMA["term_policy"])
    p.add_argument("--numerals", choices=CONFIG_SCHEMA["numerals"])
    if text:
        p.add_argument("--file", "-f")
        p.add_argument("text", nargs="*")


def build_parser():
    shared = argparse.ArgumentParser(add_help=False)
    shared.add_argument("--project-dir", dest="project_dir", default=argparse.SUPPRESS,
                        help="where to look for .thai-native/ (default: cwd)")
    shared.add_argument("--plugin-option", dest="plugin_option", action="append", default=argparse.SUPPRESS,
                        metavar="KEY=VALUE", help="Claude Code userConfig value (lowest precedence after "
                        "defaults; literal ${...} placeholders are ignored)")
    p = argparse.ArgumentParser(prog="thai_native.py", description="thai-native helper CLI",
                                parents=[shared])
    p.add_argument("--version", action="version", version=VERSION)
    sub = p.add_subparsers(dest="cmd")

    def add(name, **kw):
        return sub.add_parser(name, parents=[shared], **kw)

    c = add("context", help="compact context for the model")
    _add_common(c)
    c.add_argument("--genre", default="")
    c.add_argument("--limit", type=int, default=60)
    c.set_defaults(func=cmd_context)

    t = add("terms", help="term policies for terms found in text, or every term of one domain")
    _add_common(t)
    t.add_argument("--domain", choices=DOMAINS, help="only terms of this domain; without text, list them all")
    t.add_argument("--json", action="store_true")
    t.set_defaults(func=cmd_terms)

    l = add("lint", help="check Thai text")
    _add_common(l)
    l.add_argument("--genre", default="")
    l.add_argument("--json", action="store_true")
    l.add_argument("--strict", action="store_true", help="exit 1 if error/warn found")
    l.add_argument("--fix", action="store_true", help="apply safe autofixes (spelling) and print text")
    l.add_argument("--write", action="store_true", help="with --fix --file: write in place")
    l.add_argument("--limit", type=int, default=40)
    l.set_defaults(func=cmd_lint)

    g = add("config", help="show/set preferences")
    g.add_argument("action", nargs="?", choices=["show", "set", "unset", "reset"])
    g.add_argument("key", nargs="?")
    g.add_argument("value", nargs="?")
    g.add_argument("more", nargs="*", help="more KEY=VALUE pairs: config set particle=krap register=auto")
    g.add_argument("--project", action="store_true", help="write .thai-native/config.json in the project instead of user config")
    g.set_defaults(func=cmd_config)

    h = add("hook", help="Claude Code hook entry (stdin JSON)")
    h.add_argument("event", choices=["post", "pre", "prompt", "post-tool-use", "pre-tool-use",
                                    "user-prompt-submit", "session-start", "stop"])
    h.set_defaults(func=cmd_hook)

    d = add("check-data", help="validate data files")
    d.set_defaults(func=cmd_check_data)

    ln = add("learn", help="learn from your edits to AI drafts, locally (thai_learn.py): "
             "status | add | scan | mine | apply ID… | reject ID… | stats | forget  (learn ACTION -h)")
    ln.add_argument("--data-dir", dest="learn_data_dir",
                    help="plugin data dir (skills pass ${CLAUDE_PLUGIN_DATA}; literal placeholders are ignored)")
    ln.add_argument("learn_args", nargs=argparse.REMAINDER)
    ln.set_defaults(func=cmd_learn)

    try:  # accuracy checks live in thai_check.py; a problem there must never break context/hook
        import thai_check
        thai_check.setup_check_source(add("check-source", help="compare a Thai translation with its source"))
        thai_check.setup_compare(add("compare", help="keep-or-revert gate: draft vs revised, per paragraph"))
    except Exception:
        pass
    try:  # retrieval cards live in thai_index.py: card, search, examples, prep
        _index().add_subcommands(add)
    except Exception:
        pass
    return p


def main(argv=None) -> int:
    _setup_stdio()
    parser = build_parser()
    global _QUIET, _PROJECT_START, _PLUGIN_OPTIONS
    argv = list(sys.argv[1:] if argv is None else argv)
    is_context = "context" in argv
    is_hook = "hook" in argv
    real_stderr = sys.stderr
    _QUIET = is_context or is_hook
    if _QUIET:  # context is injected into SKILL.md, hooks gate tool calls: never fail, never write stderr
        sys.stderr = io.StringIO()
    try:
        args = parser.parse_args(argv)
    except SystemExit:
        if is_context:
            print("[thai-native] context unavailable (bad arguments) — using SKILL.md defaults")
            return 0
        if is_hook:
            return 0  # argparse exits 2, which would block the tool call in a PreToolUse hook
        raise
    finally:
        if not is_context:
            sys.stderr = real_stderr
    _PROJECT_START = _clean_path_arg(getattr(args, "project_dir", None))
    _PLUGIN_OPTIONS = {}
    for item in getattr(args, "plugin_option", None) or []:
        key, sep, value = item.partition("=")
        if sep and key.strip() in CONFIG_SCHEMA:
            _PLUGIN_OPTIONS[key.strip()] = value.strip()
    if getattr(args, "event", "").endswith("-tool-use"):
        args.event = args.event.split("-")[0]
    elif getattr(args, "event", "") == "user-prompt-submit":
        args.event = "prompt"
    if not getattr(args, "func", None):
        parser.print_help()
        return 0
    try:
        return args.func(args)
    except BrokenPipeError:
        return 0
    except (OSError, UnicodeDecodeError) as exc:
        if is_context or args.cmd == "hook":
            return 0
        print("thai-native: %s" % exc, file=sys.stderr)  # e.g. --file that does not exist
        return 2
    except Exception as exc:
        if is_context or args.cmd == "hook":
            if is_context:
                print("[thai-native] context unavailable (%s) — using SKILL.md defaults" % type(exc).__name__)
            return 0
        raise


if __name__ == "__main__":
    sys.exit(main())
