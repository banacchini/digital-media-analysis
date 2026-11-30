# ruff: noqa: E501
"""Style and SVG helpers for the Typst slide figures (light, editorial). Only rect/circle/line/text/path/g.

Fonts must exist in the Typst environment (`typst fonts`): Lato (sans) and C059 (serif headline; Alegreya lacks Polish glyphs).
"""

from __future__ import annotations

from html import escape
from pathlib import Path

from . import style as st

W, H = 1600, 900
OUT_DIR = st.FIG_DIR / "typst"
PREVIEW_DIR = OUT_DIR / "preview"

# palette (variant A)
BG = "#FBF7F2"
INK = "#1B1530"
MUTED = "#6B6480"
TRACK = "#EDE7F3"
BASE = "#CFC6DD"
MID = "#C9A6EE"
ACCENT = "#A247E3"
WARN = "#D9534F"

SANS = "Lato"
SERIF = "C059"

# type scale (px in the 1600x900 viewBox; >= 30 px everywhere)
T_HEAD = 58
T_TEXT = 32
T_SMALL = 30
T_HERO = 170

# output mode: "slide" (headline + footer + background) or "chart" (chart only, transparent, cropped)
MODE = "slide"
CROP: dict[str, tuple[int, int, int, int]] = {  # per figure: x, y, w, h of the chart-only viewBox
    "F1": (60, 190, 1500, 540),
    "F2": (50, 190, 1520, 550),
    "F3": (60, 205, 1500, 570),
    "F5": (60, 195, 1500, 565),
    "F6": (60, 190, 1500, 540),
    "F7": (60, 235, 1500, 535),
    "F4": (60, 236, 800, 530),
}
_current_fig = ""

MARGIN_X = 80
CHAR_W = 0.5  # average glyph width / font size for Lato (estimate used only for wrapping)


def num(x: float, nd: int = 1, sign: bool = False) -> str:
    return st.pl(x, nd, sign)


def wrap(text: str, size: float, width: float, cw: float = CHAR_W) -> list[str]:
    """Greedy wrap by estimated glyph width (explicit newlines kept)."""
    out: list[str] = []
    for para in text.split("\n"):
        line = ""
        for word in para.split(" "):
            cand = f"{line} {word}".strip()
            if line and len(cand) * size * cw > width:
                out.append(line)
                line = word
            else:
                line = cand
        out.append(line)
    return out


class Svg:
    def __init__(self) -> None:
        self.parts: list[str] = []

    def add(self, s: str) -> None:
        self.parts.append(s)

    def rect(self, x, y, w, h, fill, rx=0, stroke=None, sw=0, opacity=None) -> None:
        a = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
        o = f' opacity="{opacity}"' if opacity is not None else ""
        self.add(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}"{a}{o}/>'
        )

    def circle(self, cx, cy, r, fill, stroke=None, sw=0) -> None:
        a = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
        self.add(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{fill}"{a}/>')

    def line(self, x1, y1, x2, y2, stroke, sw=2, dash=None) -> None:
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" stroke-width="{sw}"{d}/>'
        )

    def path(self, d, fill="none", stroke=None, sw=2) -> None:
        a = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
        self.add(f'<path d="{d}" fill="{fill}"{a}/>')

    def text(self, x, y, s, size=T_TEXT, fill=INK, anchor="start", weight=400, family=SANS) -> None:
        self.add(
            f'<text x="{x:.1f}" y="{y:.1f}" font-family="{family}" font-size="{size}" '
            f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{escape(s)}</text>'
        )

    def block(
        self,
        x,
        y,
        s,
        size,
        width,
        fill=INK,
        weight=400,
        family=SANS,
        lh=1.22,
        anchor="start",
        cw=CHAR_W,
    ):
        """Wrapped multi-line text; returns the y below the last line."""
        lines = wrap(s, size, width, cw)
        for i, ln in enumerate(lines):
            self.text(x, y + i * size * lh, ln, size, fill, anchor, weight, family)
        return y + len(lines) * size * lh

    def headline(self, s: str) -> None:
        if MODE == "chart":
            return
        self.block(MARGIN_X, 112, s, T_HEAD, W - 2 * MARGIN_X, INK, 700, SERIF, lh=1.12, cw=0.56)

    def footer(self, s: str) -> None:
        if MODE == "chart":
            return
        n = len(wrap(s, T_SMALL, W - 2 * MARGIN_X))
        y0 = H - 28 - (n - 1) * T_SMALL * 1.22
        self.block(MARGIN_X, y0, s, T_SMALL, W - 2 * MARGIN_X, MUTED)

    def render(self) -> str:
        body = "\n".join(self.parts)
        if MODE == "chart":
            x, y, w, h = CROP[_current_fig]
            return (
                f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="{x} {y} {w} {h}">\n'
                f"{body}\n</svg>\n"
            )
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">\n'
            f'<rect x="0" y="0" width="{W}" height="{H}" fill="{BG}"/>\n{body}\n</svg>\n'
        )


def new() -> Svg:
    return Svg()


def write(name: str, steps: list[str]) -> list[Path]:
    out = OUT_DIR / "chart" if MODE == "chart" else OUT_DIR
    out.mkdir(parents=True, exist_ok=True)
    paths = []
    for k, svg in enumerate(steps, 1):
        p = out / f"{name}_s{k}.svg"
        p.write_text(svg)
        paths.append(p)
    return paths
