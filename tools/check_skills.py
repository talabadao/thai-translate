#!/usr/bin/env python3
"""Validate skills/*/SKILL.md against the Agent Skills spec + this repo's token budget.

Checks:
- frontmatter exists, `name` matches folder, lowercase letters/digits/hyphens, <= 64 chars
- `description` present, <= 1024 chars
- body <= 500 lines (Agent Skills best practice)
- every relative path mentioned in backticks (references/…, scripts/…, data/…) exists
- core skill body stays inside the token budget (approx. chars → tokens)
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
SPEC_KEYS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
# measured on Claude (Oct 2026, claude -p usage): Thai ≈ 3.0 chars/token, English ≈ 3.1-4 chars/token
# 3,200 until 0.2.2; 0.3.0 adds six genres beyond tech (office, academic, social, article, personal,
# application): ~250 tokens of routing rows that every Thai task needs to pick the right file, plus
# headroom for the particle and setup rules
BUDGET_TOKENS = {"thai-writing": 3600}


def estimate_tokens(text: str) -> int:
    thai = len(re.findall(r"[฀-๿]", text))
    other = len(text) - thai
    return int(thai / 2.8 + other / 3.5)


def parse_frontmatter(text: str):
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if not m:
        return None, text
    fm = {}
    key = None
    for line in m.group(1).splitlines():
        if re.match(r"^[A-Za-z0-9_-]+:", line):
            key, _, val = line.partition(":")
            fm[key.strip()] = val.strip().strip('"').strip("'")
        elif key and line.startswith((" ", "\t")):
            fm[key] = (fm[key] + " " + line.strip()).strip()
    return fm, m.group(2)


def main() -> int:
    problems = []
    report = []
    for skill_md in sorted(SKILLS.glob("*/SKILL.md")):
        folder = skill_md.parent
        text = skill_md.read_text(encoding="utf-8")
        fm, body = parse_frontmatter(text)
        rel = skill_md.relative_to(ROOT)
        if fm is None:
            problems.append("%s: missing frontmatter" % rel)
            continue
        name = fm.get("name", "")
        if name != folder.name:
            problems.append("%s: name %r != folder %r" % (rel, name, folder.name))
        if not NAME_RE.match(name) or len(name) > 64:
            problems.append("%s: invalid name %r" % (rel, name))
        # skills Claude loads on its own are the portable ones (claude.ai zip, npx skills):
        # Agent Skills spec keys only, or claude.ai rejects the upload
        extra = set(fm) - SPEC_KEYS
        if fm.get("disable-model-invocation", "").lower() != "true" and extra:
            problems.append("%s: non-spec frontmatter keys in a portable skill: %s" % (rel, ", ".join(sorted(extra))))
        desc = fm.get("description", "")
        if not desc:
            problems.append("%s: missing description" % rel)
        elif len(desc) > 1024:
            problems.append("%s: description too long (%d > 1024)" % (rel, len(desc)))
        lines = body.count("\n") + 1
        if lines > 500:
            problems.append("%s: body has %d lines (> 500)" % (rel, lines))
        for ref in set(re.findall(r"`((?:references|scripts|data|examples)/[^`\s]+)`", body)):
            if "<" in ref or "*" in ref:
                continue
            if not (folder / ref).exists():
                problems.append("%s: referenced file missing: %s" % (rel, ref))
        tokens = estimate_tokens(body)
        budget = BUDGET_TOKENS.get(folder.name)
        if budget and tokens > budget:
            problems.append("%s: body ≈%d tokens > budget %d" % (rel, tokens, budget))
        report.append("%-16s desc %4d chars · body %3d lines ≈%5d tokens%s" % (
            folder.name, len(desc), lines, tokens,
            "  (user-invoked only)" if fm.get("disable-model-invocation", "").lower() == "true" else ""))
    refs = sorted((SKILLS / "thai-writing" / "references").rglob("*.md"))
    for ref in refs:
        t = ref.read_text(encoding="utf-8")
        report.append("  ref %-34s ≈%5d tokens" % (ref.relative_to(SKILLS / "thai-writing"), estimate_tokens(t)))
    print("\n".join(report))
    if problems:
        print("\n".join(problems))
        return 1
    print("check_skills: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
