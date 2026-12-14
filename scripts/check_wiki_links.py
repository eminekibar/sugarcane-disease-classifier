"""Fail if a relative link or image in the wiki sources points to a missing file.

Usage: python scripts/check_wiki_links.py docs/wiki
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

LINK = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)\)")


def broken_links(wiki_dir: Path) -> list[str]:
    problems = []
    for page in sorted(wiki_dir.glob("*.md")):
        text = page.read_text(encoding="utf-8")
        for target in LINK.findall(text):
            if re.match(r"^[a-z]+:|^#|^mailto:", target):
                continue
            path = target.split("#", 1)[0]
            if path and not (wiki_dir / path).exists():
                problems.append(f"{page.name}: {target}")
    return problems


def main(argv: list[str]) -> int:
    wiki_dir = Path(argv[1] if len(argv) > 1 else "docs/wiki")
    problems = broken_links(wiki_dir)
    for p in problems:
        print(f"broken link: {p}")
    print(f"{len(list(wiki_dir.glob('*.md')))} pages checked, {len(problems)} broken links")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
