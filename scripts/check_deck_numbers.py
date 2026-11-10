# ruff: noqa: E501
"""Check that deck .typ files contain no numbers outside claim helpers.

Flagged: decimals with a comma and integers >= 100 (also "7 715" style). Allowed: slide numbers, times,
dates, data version names, units (pt, cm, %, ...), numbers inside the helper calls #c/#cci/#cv/#chip.

    uv run --frozen python scripts/check_deck_numbers.py
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

HELPER = re.compile(r"#?\b(?:c|cci|cv|chip|ver|chips)\(\s*\"[^\"]*\"[^)]*\)")
STRING_ID = re.compile(r"\"[a-z0-9]+(?:-[a-z0-9]+)+\"")  # claim ids / file stems in strings
UNIT = re.compile(r"\d+(?:\.\d+)?(?:(?:pt|cm|mm|em|fr|deg|ppi)\b|%)")
ID_TAIL = re.compile(
    r"[A-Za-z][\w.]*(?:-[A-Za-z0-9.]+)*-\d+"
)  # d-share-1820, audit-fixes-2026-11-08
DATE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")
VERSION = re.compile(r"\bv[01]\b")
PATH = re.compile(r"[\w./-]+\.(?:svg|json|md|py|typ|csv|yaml|tex)\b")
BAD = [
    ("decimal with comma", re.compile(r"\d+,\d+")),
    ("integer >= 100", re.compile(r"(?<![\w#.])\d{3,}(?![\w.])")),
    ("grouped integer", re.compile(r"\b\d{1,3}(?:[ \u00a0\u202f]\d{3})+\b")),
]


def files() -> list[Path]:
    d = ROOT / "deck"
    return sorted(
        [
            *d.glob("*.typ"),
            *d.glob("sections/*.typ"),
            *d.glob("minimal/*.typ"),
            *d.glob("minimal/sections/*.typ"),
        ]
    )


def main() -> int:
    n = 0
    for p in files():
        for i, line in enumerate(p.read_text().splitlines(), 1):
            text = re.sub(r"(?<![\\\"])//.*", "", line)
            text = HELPER.sub("", text)
            for rx in (DATE, UNIT, VERSION, PATH, STRING_ID, ID_TAIL):
                text = rx.sub("", text)
            for name, rx in BAD:
                for m in rx.finditer(text):
                    print(f"{p.relative_to(ROOT)}:{i}: {name}: '{m.group(0)}'")
                    n += 1
    print("OK: no loose numbers" if n == 0 else f"{n} loose number(s)")
    return 1 if n else 0


if __name__ == "__main__":
    sys.exit(main())
