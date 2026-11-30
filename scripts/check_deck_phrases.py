# ruff: noqa: E501
"""Lint deck/**/*.typ and deck/NOTES.md for forbidden phrasings (list imported from the preprint linter).

uv run --frozen python scripts/check_deck_phrases.py
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lint_preprint_phrases import FORBIDDEN, ROOT  # noqa: E402


def files() -> list[Path]:
    d = ROOT / "deck"
    return sorted(
        [
            *d.glob("*.typ"),
            *d.glob("sections/*.typ"),
            *d.glob("minimal/*.typ"),
            *d.glob("minimal/sections/*.typ"),
            d / "NOTES.md",
        ]
    )


def main() -> int:
    n = 0
    for p in files():
        if not p.exists():
            continue
        for i, line in enumerate(p.read_text().splitlines(), 1):
            text = re.sub(r"(?<![\\\"])//.*", "", line) if p.suffix == ".typ" else line
            for name, pat in FORBIDDEN.items():
                for m in re.finditer(pat, text, flags=re.IGNORECASE):
                    ctx = text[max(0, m.start() - 30) : m.end() + 30]
                    print(f"{p.relative_to(ROOT)}:{i}: forbidden '{name}': ...{ctx}...")
                    n += 1
    print("OK: no forbidden phrases" if n == 0 else f"{n} forbidden phrase(s)")
    return 1 if n else 0


if __name__ == "__main__":
    sys.exit(main())
