#!/usr/bin/env python3
"""Replace the YOUR_GITHUB_USER / YOUR_NAME placeholders before publishing.

  python3 tools/set_owner.py <github-username> "<Your Name>"

Then run: python3 tools/build_exports.py && git commit -am "Set owner"
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKIP = {".git", "dist", "bench", "docs", "__pycache__"}
SUFFIXES = {".md", ".json", ".py", ".txt", ".mdc", ".yml", ""}


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    user, name = sys.argv[1], sys.argv[2]
    changed = 0
    for path in ROOT.rglob("*"):
        if path.is_dir() or SKIP & set(path.relative_to(ROOT).parts) or path.suffix not in SUFFIXES:
            continue
        if path.name == "set_owner.py":
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        new = text.replace("YOUR_GITHUB_USER", user).replace("YOUR_NAME", name)
        if new != text:
            path.write_text(new, encoding="utf-8")
            changed += 1
            print("updated", path.relative_to(ROOT))
    print("%d files updated. Now run: python3 tools/build_exports.py" % changed)
    return 0


if __name__ == "__main__":
    sys.exit(main())
