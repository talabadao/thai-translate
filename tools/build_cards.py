#!/usr/bin/env python3
"""Build skills/thai-writing/assets/cards.jsonl, the retrieval cards (docs/research/08 §6, §8.2).

Sources (edit these, not cards.jsonl):
  skills/thai-writing/references/**/*.md
      `core` and `register` text: regions between `<!-- card: ID key=val,val … -->` and
      `<!-- /card -->` (several regions with one ID are joined in order; attributes on the first).
      Region text is compacted for injection: fences, <example> tags, `> ` quotes, bold markers and
      lines that start with ❌ are dropped (cards pushed before writing show ✅ only); with
      `brief=1` the "เพราะ…" reason at the end of each numbered rule is dropped too, and
      `drop=4,5` leaves out numbered items 4 and 5 (steps the hook already covers).
      `pattern` text: table rows of translation.md / ai-isms.md picked by tools/card_src/specs.py.
      `example` cards: every <example> block of references/genres/*.md.
  skills/thai-writing/assets/patterns.json   one `lint` card per rule (title = message, fix,
      the closest bad/good example pair).
  tools/card_src/specs.py   triggers with hit/miss examples, lint links, register keywords, titles.

Checks: unique IDs, token limits (core ≤ 500, pattern/lint/register ≤ 150, example ≤ 350, estimated
like tools/check_skills.py), every trigger compiles and fires on its `hit` and not on its `miss`
examples, every lint ID (cards and links) exists in patterns.json, every anchor/row is used once.

Run: python3 tools/build_cards.py           write cards.jsonl
     python3 tools/build_cards.py --check   exit 1 if cards.jsonl is stale or a check fails (CI)
     python3 tools/build_cards.py --stats   token size of every card
"""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "thai-writing"
REF = SKILL / "references"
OUT = SKILL / "assets" / "cards.jsonl"
PATTERNS_JSON = SKILL / "assets" / "patterns.json"
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(SKILL / "scripts"))

from check_skills import estimate_tokens  # noqa: E402
from card_src import specs  # noqa: E402
import thai_index as ti  # noqa: E402

ANCHOR_RX = re.compile(r"^<!--\s*card:\s*([\w.-]+)((?:\s+[\w-]+=[^\s>]+)*)\s*-->\s*$")
END_RX = re.compile(r"^<!--\s*/card\s*-->\s*$")
KIND_ORDER = {k: i for i, k in enumerate(["core", "register", "pattern", "lint", "example"])}
FIELD_ORDER = ["id", "kind", "title", "genre", "task", "register", "act", "particle", "trigger_en", "trigger_kw",
               "scope", "priority", "text", "good", "bad", "fix", "src_en", "lint", "category", "severity",
               "tokens", "src"]
GENRE_FILES = ["jira", "code-review", "chat", "email", "slides", "docs", "ux", "official", "business", "academic", "article", "social", "application", "personal"]


class BuildError(Exception):
    pass


def rel(path: Path) -> str:
    return path.relative_to(SKILL).as_posix()


# --------------------------------------------------------------------------- markdown sources

def parse_anchors(path: Path, errors: list) -> dict:
    """{id: {"attrs": {...}, "chunks": [text, …], "line": first line}} for one file."""
    out = {}
    cur = None
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        m = ANCHOR_RX.match(line.strip())
        if m:
            if cur:
                errors.append("%s:%d: card %s opened inside card %s" % (rel(path), n, m.group(1), cur[0]))
            attrs = dict(kv.split("=", 1) for kv in m.group(2).split())
            entry = out.setdefault(m.group(1), {"attrs": {}, "chunks": [], "line": n})
            for k, v in attrs.items():
                entry["attrs"][k] = v
            cur = (m.group(1), [])
            continue
        if END_RX.match(line.strip()):
            if not cur:
                errors.append("%s:%d: <!-- /card --> without an open card" % (rel(path), n))
                continue
            out[cur[0]]["chunks"].append("\n".join(cur[1]))
            cur = None
            continue
        if line.strip().startswith("<!--") and "card" in line:
            errors.append("%s:%d: malformed card anchor: %s" % (rel(path), n, line.strip()))
        if cur:
            cur[1].append(line)
    if cur:
        errors.append("%s: card %s is not closed" % (rel(path), cur[0]))
    return out


def compact(text: str, brief: bool = False, drop=()) -> str:
    """Markdown region → card text (see module docstring). drop: numbered items to leave out."""
    out = []
    label_next = False
    for line in text.splitlines():
        m = re.match(r"^\s*(\d+)\.\s", line)
        if m and m.group(1) in drop:
            continue
        s = line.rstrip()
        if re.match(r"^\s*<example>\s*$", s):
            label_next = True  # the first line of an <example> block is its label
            continue
        if re.match(r"^\s*(?:```|~~~)", s) or re.match(r"^\s*</example>\s*$", s) or s.strip().startswith("<!--"):
            continue
        if label_next and s.strip():
            s, label_next = "ตัวอย่าง: " + s.strip(), False
        s = re.sub(r"^>\s?", "", s)
        if re.match(r"^\s*(?:[-*•]\s*)?❌", s):
            continue
        s = re.sub(r"^#{2,6}\s+(.*)$", r"\1:", s)
        s = s.replace("**", "")
        s = re.sub(r"(?<=\S) {3,}", "  ", s)
        s = re.sub(r"^ {3,}", "  ", s)
        if brief and re.match(r"^\s*\d+\.\s", s):
            s = re.sub(r"\s+เพราะ\S.*$|\s+เพราะ\s.*$", "", s)
        if s.strip():
            out.append(s)
    return "\n".join(out).strip()


def table_rows(path: Path) -> list:
    """[(header_cells, cells, line_no)] for every data row of every table in the file."""
    rows = []
    header = None
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.startswith("|"):
            header = None
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if all(re.match(r"^:?-{3,}:?$", c) for c in cells if c):
            continue
        if header is None:
            header = cells
            continue
        rows.append((header, cells, n))
    return rows


def find_row(path: Path, key: str, errors: list, label: str):
    rows = table_rows(path)
    exact = [r for r in rows if r[1][0] == key]
    hits = exact or [r for r in rows if key in r[1][0]]
    if len(hits) != 1:
        errors.append("%s: row key %r matches %d rows in %s" % (label, key, len(hits), rel(path)))
        return None
    return hits[0]


def _strip_cell(cell: str) -> str:
    return re.sub(r"^❌\s*", "", cell.replace("**", "").replace("`", "")).strip()


def render_row(header: list, cells: list) -> str:
    cells = [_strip_cell(c) for c in cells]
    if len(cells) == 2:
        return "%s: %s" % (cells[0], cells[1])
    # ❌ columns are left out: register cards are pushed before writing (✅ only)
    parts = ["%s %s" % (_strip_cell(h), c) for h, c in zip(header[1:], cells[1:]) if c and not h.startswith("❌")]
    return "%s: %s" % (cells[0], " · ".join(parts))


# --------------------------------------------------------------------------- card builders

def core_cards(errors: list, used_anchors: set) -> list:
    cards = []
    files = [REF / "genres" / (g + ".md") for g in GENRE_FILES] + [REF / "translation.md"]
    for path in files:
        anchors = parse_anchors(path, errors)
        for cid, entry in anchors.items():
            if not cid.endswith(".core"):
                continue
            used_anchors.add((path, cid))
            attrs = entry["attrs"]
            brief = attrs.get("brief") == "1"
            drop = [d for d in attrs.get("drop", "").split(",") if d]
            text = "\n".join(compact(c, brief, drop) for c in entry["chunks"])
            genre = [g for g in attrs.get("genre", "").split(",") if g]
            if not genre:
                errors.append("%s: %s needs genre=…" % (rel(path), cid))
            cards.append({
                "id": cid, "kind": "core", "title": specs.CORE_TITLES.get(cid, cid),
                "genre": genre, "task": [t for t in attrs.get("task", "write").split(",") if t],
                "register": [r for r in attrs.get("register", "").split(",") if r],
                "text": text, "src": "%s#L%d" % (rel(path), entry["line"]),
            })
        expected = path.stem + ".core" if path.parent.name == "genres" else "translate.core"
        if expected not in anchors:
            errors.append("%s: no <!-- card: %s … --> region" % (rel(path), expected))
    return cards


def register_cards(errors: list, used_anchors: set) -> list:
    cards = []
    path = REF / "context-register.md"
    anchors = parse_anchors(path, errors)
    for prio, spec in enumerate(specs.REGISTER):
        parts = []
        for src, key in spec.get("rows") or []:
            row = find_row(SKILL / src, key, errors, spec["id"])
            if row:
                parts.append(render_row(row[0], row[1]))
        entry = anchors.get(spec["id"])
        if entry:
            used_anchors.add((path, spec["id"]))
            parts.extend(compact(c, entry["attrs"].get("brief") == "1") for c in entry["chunks"])
        if not parts:
            errors.append("%s: no text (rows or <!-- card: %s --> region in %s)" % (spec["id"], spec["id"], rel(path)))
        cards.append({
            "id": spec["id"], "kind": "register", "title": spec["title"], "register": spec.get("register", []),
            "act": spec.get("act", []), "trigger_kw": spec["trigger"], "scope": spec["scope"], "priority": prio,
            "text": "\n".join(p for p in parts if p),
            "src": "%s#L%d" % (rel(path), entry["line"]) if entry else rel(path),
        })
        _check_trigger(spec, errors)
    for cid in anchors:
        if cid.startswith("reg.") and cid not in {s["id"] for s in specs.REGISTER}:
            errors.append("%s: anchor %s has no spec in tools/card_src/specs.py REGISTER" % (rel(path), cid))
    return cards


def pattern_cards(errors: list) -> list:
    cards = []
    for spec in specs.PATTERNS:
        path = SKILL / spec["src"]
        row = find_row(path, spec["row"], errors, spec["id"])
        if not row:
            continue
        header, cells, line = row
        if len(cells) < 4:
            errors.append("%s: row has %d cells" % (spec["id"], len(cells)))
            continue
        head0 = header[0]
        card = {"id": spec["id"], "kind": "pattern", "task": ["translate", "polish"]}
        if head0.startswith("โครง EN"):        # translation.md §2: structure | ✅ | fix | ❌
            m = re.match(r"^\*\*(.+?)\*\*\s*(.*)$", cells[0])
            card["title"] = spec.get("title") or (m.group(1) if m else _strip_cell(cells[0]))
            card["src_en"] = m.group(2).strip() if m else ""
            card["good"], card["fix"], card["bad"] = _strip_cell(cells[1]), _strip_cell(cells[2]), _strip_cell(cells[3])
        elif head0 == "EN":                     # translation.md §4: EN | ✅ chat | ✅ formal | ❌
            card["title"] = spec.get("title") or _strip_cell(cells[0])
            team, formal = _strip_cell(cells[1]), _strip_cell(cells[2])
            card["good"] = team if team == formal else "แชต: %s · ทางการ: %s" % (team, formal)
            card["fix"], card["bad"] = "", _strip_cell(cells[3])
        elif head0 == "รูปที่เจอ":              # ai-isms.md: found | why | instead | kind
            card["title"] = spec.get("title") or _strip_cell(cells[0])
            card["good"], card["fix"], card["bad"] = _strip_cell(cells[2]), _strip_cell(cells[1]), _strip_cell(cells[0])
        else:
            errors.append("%s: unknown table layout %r in %s" % (spec["id"], head0, spec["src"]))
            continue
        card["trigger_en"] = spec["trigger"]
        card["lint"] = list(spec.get("lint") or [])
        card["src"] = "%s#L%d" % (spec["src"], line)
        _check_trigger(spec, errors)
        cards.append(card)
    return cards


def _check_trigger(spec: dict, errors: list) -> None:
    try:
        rx = re.compile(spec["trigger"], re.I | re.M)
    except re.error as exc:
        errors.append("%s: trigger does not compile: %s" % (spec["id"], exc))
        return
    if not spec.get("hit") or not spec.get("miss"):
        errors.append("%s: trigger needs hit and miss examples" % spec["id"])
    for s in spec.get("hit") or []:
        if not rx.search(s):
            errors.append("%s: trigger misses hit example: %s" % (spec["id"], s))
    for s in spec.get("miss") or []:
        if rx.search(s):
            errors.append("%s: trigger fires on miss example: %s" % (spec["id"], s))


def lint_cards(rules: list) -> list:
    cards = []
    for rule in rules:
        if rule.get("id"):
            card = ti.lint_card_from_rule(rule)
            card.pop("tokens", None)
            cards.append(card)
    return cards


def example_cards(errors: list) -> list:
    cards = []
    for genre in GENRE_FILES:
        path = REF / "genres" / (genre + ".md")
        text = path.read_text(encoding="utf-8")
        for n, m in enumerate(re.finditer(r"<example>\n?(.*?)</example>", text, re.S), start=1):
            body = m.group(1).strip("\n")
            lines = body.splitlines()
            title = lines[0].strip() if lines else ""
            rest = "\n".join(lines[1:])
            line_no = text.count("\n", 0, m.start()) + 1
            card = {"id": "ex.%s.%d" % (genre, n), "kind": "example", "title": title, "genre": [genre],
                    "text": compact_example(rest), "src": "%s#L%d" % (rel(path), line_no)}
            reg = re.findall(r"\b(formal|business|team|casual|social)\b", title)
            if reg:
                card["register"] = sorted(set(reg))
            if "persona ครับ" in title:
                card["particle"] = "krap"
            elif "persona ค่ะ" in title:
                card["particle"] = "ka"
            cards.append(card)
    return cards


def compact_example(text: str) -> str:
    out = []
    for line in text.splitlines():
        s = line.rstrip()
        if re.match(r"^\s*(?:```|~~~)", s):
            continue
        s = re.sub(r"^>\s?", "", s).replace("**", "")
        if s.strip():
            out.append(s)
    return "\n".join(out).strip()


# --------------------------------------------------------------------------- build + checks

def card_tokens(card: dict) -> int:
    return estimate_tokens(ti.card_body(card, "full"))


def build() -> tuple:
    errors = []
    used = set()
    rules = json.loads(PATTERNS_JSON.read_text(encoding="utf-8")).get("rules", [])
    rule_ids = {r.get("id") for r in rules}
    cards = core_cards(errors, used) + register_cards(errors, used) + pattern_cards(errors) + lint_cards(rules) \
        + example_cards(errors)
    # anchors nobody used (typo in an ID)
    for path in sorted(REF.rglob("*.md")):
        for cid in parse_anchors(path, []):
            if (path, cid) not in used:
                errors.append("%s: anchor %s is not used by any card" % (rel(path), cid))
    seen = set()
    for card in cards:
        cid = card["id"]
        if cid.lower() in seen:
            errors.append("duplicate card id %s" % cid)
        seen.add(cid.lower())
        card["tokens"] = card_tokens(card)
        limit = ti.CARD_LIMITS[card["kind"]]
        if card["tokens"] > limit:
            errors.append("%s: %d tokens > %d (%s)" % (cid, card["tokens"], limit, card["kind"]))
        for lid in card.get("lint") or []:
            if lid not in rule_ids:
                errors.append("%s: links unknown lint rule %s" % (cid, lid))
        if card["kind"] == "lint" and cid not in rule_ids:
            errors.append("lint card %s has no rule in patterns.json" % cid)
    cards.sort(key=lambda c: KIND_ORDER[c["kind"]])  # stable: source order inside each kind
    ordered = [{k: c[k] for k in FIELD_ORDER if k in c and c[k] not in ("", [], None)} for c in cards]
    return ordered, errors


def serialize(cards: list) -> str:
    return "".join(json.dumps(c, ensure_ascii=False) + "\n" for c in cards)


def lint_link_report(cards: list) -> list:
    """Pattern cards whose ❌ text no linked regex lint rule catches (informational)."""
    rules = {r.get("id"): r for r in json.loads(PATTERNS_JSON.read_text(encoding="utf-8")).get("rules", [])}
    out = []
    for c in cards:
        if c["kind"] != "pattern" or not c.get("lint") or not c.get("bad"):
            continue
        hits = []
        for lid in c["lint"]:
            r = rules.get(lid) or {}
            if r.get("type", "regex") == "regex" and r.get("pattern"):
                if re.search(r["pattern"], c["bad"], re.M):
                    hits.append(lid)
            else:
                hits.append(lid + "(builtin)")
        if not hits:
            out.append("%s: no linked regex rule matches ❌ %r" % (c["id"], c["bad"]))
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true", help="fail if cards.jsonl is stale or invalid")
    ap.add_argument("--stats", action="store_true", help="print token sizes")
    args = ap.parse_args()
    cards, errors = build()
    if args.stats:
        by_kind = {}
        for c in cards:
            by_kind.setdefault(c["kind"], []).append(c["tokens"])
            print("%-22s %-8s %4d  %s" % (c["id"], c["kind"], c["tokens"], c.get("title", "")[:50]))
        for k, v in by_kind.items():
            print("%-8s n=%-3d tokens median %d max %d" % (k, len(v), sorted(v)[len(v) // 2], max(v)))
        for line in lint_link_report(cards):
            print("note: " + line)
    if errors:
        print("\n".join("error: " + e for e in errors))
        print("build_cards: %d problem(s)" % len(errors))
        return 1
    text = serialize(cards)
    counts = {}
    for c in cards:
        counts[c["kind"]] = counts.get(c["kind"], 0) + 1
    summary = ", ".join("%s %d" % (k, counts[k]) for k in KIND_ORDER if k in counts)
    if args.check:
        current = OUT.read_text(encoding="utf-8") if OUT.is_file() else ""
        if current != text:
            old = {json.loads(l)["id"]: l for l in current.splitlines() if l.strip()}
            new = {json.loads(l)["id"]: l for l in text.splitlines() if l.strip()}
            changed = sorted(k for k in set(old) | set(new) if old.get(k) != new.get(k))
            print("cards.jsonl is stale (%d cards differ: %s) — run python3 tools/build_cards.py and commit"
                  % (len(changed), ", ".join(changed[:12]) + (" …" if len(changed) > 12 else "")))
            return 1
        print("build_cards: cards.jsonl up to date (%s)" % summary)
        return 0
    OUT.write_text(text, encoding="utf-8")
    print("wrote %s (%d cards: %s, %d KB)" % (OUT.relative_to(ROOT), len(cards), summary, len(text.encode("utf-8")) // 1024))
    return 0


if __name__ == "__main__":
    sys.exit(main())
