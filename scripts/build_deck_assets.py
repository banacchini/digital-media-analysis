# ruff: noqa: E501
"""Derive deck-local copies of chart SVGs whose labels are reworded for the slides.

    uv run --frozen python scripts/build_deck_assets.py

reports/figures/ is read-only for the deck, so reworded labels live in deck/assets/ (regenerated here).
"""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHART = ROOT / "reports/figures/typst/chart"
OUT = ROOT / "deck/assets"

# chart -> (old text, new text); only text node contents are replaced
REWORD = {
    "F2_s3": [
        (">Pisze kobieta<", ">Swipuje kobieta<"),
        (">Pisze mężczyzna<", ">Swipuje mężczyzna<"),
    ],
}


def main() -> None:
    OUT.mkdir(exist_ok=True)
    for name, pairs in REWORD.items():
        svg = (CHART / f"{name}.svg").read_text()
        for old, new in pairs:
            assert old in svg, (name, old)
            svg = svg.replace(old, new)
        (OUT / f"{name}.svg").write_text(svg)
        print(f"wrote deck/assets/{name}.svg")


if __name__ == "__main__":
    main()
