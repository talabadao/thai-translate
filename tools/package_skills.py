#!/usr/bin/env python3
"""Build upload packages into dist/:

  dist/thai-writing.zip        claude.ai "Customize > Skills" upload (Agent Skills spec frontmatter only)
  dist/thai-native-plugin.zip  claude.ai / Cowork "Upload plugin" (the whole plugin, no dev files)

claude.ai rejects unknown frontmatter keys, so only the six spec keys are kept.
The user-invoked helper skills (polish/translate/config/term) depend on a local shell and
config files, so the skill zip ships only the core skill; the plugin zip ships everything.
"""
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
ALLOWED = ("name", "description", "license", "compatibility", "metadata", "allowed-tools")
PLUGIN_INCLUDE = [".claude-plugin", "skills", "hooks", "README.md", "README.en.md", "LICENSE"]
SKIP_PARTS = {"__pycache__", ".DS_Store"}


def strip_frontmatter(text: str) -> str:
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return text
    kept, keep = [], False
    for line in m.group(1).splitlines():
        if re.match(r"^[A-Za-z0-9_-]+:", line):
            keep = line.split(":", 1)[0] in ALLOWED
        if keep:
            kept.append(line)
    return "---\n" + "\n".join(kept) + "\n---\n" + text[m.end():]


def add_tree(zf: zipfile.ZipFile, src: Path, arc_prefix: str, transform=None):
    for path in sorted(src.rglob("*")):
        if path.is_dir() or SKIP_PARTS & set(path.parts):
            continue
        arc = arc_prefix + "/" + path.relative_to(src).as_posix()
        if transform and path.name == "SKILL.md":
            zf.writestr(arc, transform(path.read_text(encoding="utf-8")))
        else:
            zf.write(path, arc)


def main() -> int:
    DIST.mkdir(exist_ok=True)
    skill = ROOT / "skills" / "thai-writing"
    out = DIST / "thai-writing.zip"
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
        add_tree(zf, skill, "thai-writing", transform=strip_frontmatter)
    print("wrote", out.relative_to(ROOT), "(%d KB)" % (out.stat().st_size // 1024))

    out = DIST / "thai-native-plugin.zip"
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
        for name in PLUGIN_INCLUDE:
            p = ROOT / name
            if p.is_dir():
                add_tree(zf, p, "thai-native/" + name)
            elif p.is_file():
                zf.write(p, "thai-native/" + name)
    print("wrote", out.relative_to(ROOT), "(%d KB)" % (out.stat().st_size // 1024))
    return 0


if __name__ == "__main__":
    sys.exit(main())
