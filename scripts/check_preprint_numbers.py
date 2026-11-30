"""Check that decimals and integers >= 100 in paper/preprint/main.tex come from \\claim macros.

Strips comments, claim macros, refs, URLs and a small whitelist, then reports remaining numerals.

    uv run --frozen python scripts/check_preprint_numbers.py
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEX = ROOT / "paper/preprint/main.tex"

# Explicit whitelist (dates, identifiers that look like numbers).
WHITELIST: set[str] = {"5.5"}  # model name "Sonnet 5.5" in the AI disclosure


def strip(src: str) -> str:
    src = re.sub(r"(?<!\\)%.*", "", src)  # comments
    src = re.sub(r"\\claim(v|ci)?\{[^}]*\}", " ", src)
    src = re.sub(
        r"\\(cite|ref|label|includegraphics|input|url|bibliography\w*)(\[[^\]]*\])?\{[^}]*\}",
        " ",
        src,
    )
    src = re.sub(r"\\texttt\{[^}]*\}", " ", src)
    src = re.sub(
        r"\\(documentclass|usepackage|setlength|setcounter|renewcommand|newcommand)[^\n]*", " ", src
    )
    src = re.sub(r"\\begin\{tabularx\}\{[^}]*\}\{[^}]*\}", " ", src)
    src = re.sub(r"width=[0-9.]+", " ", src)
    return src


def main() -> int:
    body = strip(TEX.read_text()).split("\\begin{document}")[-1]
    bad = []
    for i, line in enumerate(body.splitlines(), 1):
        for m in re.finditer(r"\d+[,.]\d+|\d{3,}", line):
            if m.group(0) not in WHITELIST:
                bad.append((i, m.group(0), line.strip()[:90]))
    macros = len(re.findall(r"\\claim(?:v|ci)?\{", TEX.read_text()))
    print(f"\\claim macros used: {macros}")
    if bad:
        print(f"NUMBERS NOT FROM MACROS: {len(bad)}")
        for b in bad:
            print("  ", b)
        return 1
    print("OK: no decimal numbers or integers >= 100 outside \\claim macros")
    return 0


if __name__ == "__main__":
    sys.exit(main())
