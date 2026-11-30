# ruff: noqa: E501
"""Lint paper/preprint/main.tex for forbidden phrasings (prompt B, section 5).

uv run --frozen python scripts/lint_preprint_phrases.py
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEX = ROOT / "paper/preprint/main.tex"

FORBIDDEN = {
    "preferują/preferencja": r"preferuj\w*",
    "wolą": r"\bwol[ąa]\b",
    "premia": r"\bpremi\w*",
    "powoduje": r"powoduj\w*",
    "wygrywa": r"wygryw\w*",
    "dowodzi": r"dowodz\w*",
    "potwierdza gust": r"potwierdza\w* gust",
    "replikacja Brucha i Newmana": r"replikacj\w+ Brucha",
    "silna hierarchia akceptacji": r"silna hierarchia akceptacji",
    "H1 obalona": r"H1 obalon\w*",
    "styl życia nie ma znaczenia": r"styl\w* życia nie ma znaczenia",
    "wpływ": r"wpływ\w*",
    "dotyczy tylko kobiet": r"dotyczy tylko kobiet",
    "dużo większy": r"dużo większ\w*",
}


def main() -> int:
    n = 0
    for i, line in enumerate(TEX.read_text().splitlines(), 1):
        text = re.sub(r"(?<!\\)%.*", "", line)
        for name, pat in FORBIDDEN.items():
            for m in re.finditer(pat, text, flags=re.IGNORECASE):
                print(
                    f"line {i}: forbidden '{name}': ...{text[max(0, m.start() - 30) : m.end() + 30]}..."
                )
                n += 1
    print("OK: no forbidden phrases" if n == 0 else f"{n} forbidden phrase(s)")
    return 1 if n else 0


if __name__ == "__main__":
    sys.exit(main())
