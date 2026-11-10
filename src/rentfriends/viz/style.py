"""Shared figure style for the preprint (`paper`) and the presentation (`slide`).

Replaces the three earlier styles (H1 notebook, ``h2_figs.STYLE``, H3a ``theme.json``).
Reads only aggregates; never touches `bio` or `user_key`.

Design rules enforced here:
- every series has its own marker *and* line style, not colour alone (violet and blue merge
  under protanopia, see ``style_check.png``);
- OR axes are logarithmic with a reference line at 1; bars start at zero;
- decimal comma and Polish typography in all labels;
- paper: 16 cm / 7.8 cm wide, fonts >= 8 pt at final size, PDF with embedded TrueType;
- slide: 16:9, fonts >= 14 pt, thicker lines, SVG with text converted to paths.
"""

from __future__ import annotations

import json
from collections.abc import Iterable
from pathlib import Path
from typing import Literal

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter

Variant = Literal["paper", "slide"]
VARIANTS: tuple[Variant, ...] = ("paper", "slide")

REPO = Path(__file__).resolve().parents[3]
FIG_DIR = REPO / "reports" / "figures"
FONT_DIR = REPO / "reports" / "assets" / "fonts"
FONT_FAMILY = "Plus Jakarta Sans"

# --- palette (fixed by the project) -------------------------------------------------------
PURPLE = "#A247E3"
PURPLE_INK = "#8B34C4"
BLUE = "#234CE0"
GRAY = "#595959"
HAIR = "#D5D2CB"
CORAL = "#D9534F"
INK = "#1A1A1A"
BG = "#FFFFFF"

# --- series encoding: colour + marker + line style --------------------------------------
SERIES = [
    {"color": PURPLE_INK, "marker": "o", "ls": "-"},
    {"color": BLUE, "marker": "s", "ls": "--"},
    {"color": GRAY, "marker": "^", "ls": ":"},
    {"color": CORAL, "marker": "D", "ls": "-."},
]

# --- sizes ---------------------------------------------------------------------------------
CM = 1 / 2.54
PAPER_FULL_W = 16.0 * CM  # single-column `article`
PAPER_HALF_W = 7.8 * CM
SLIDE_SIZE = (13.333, 7.5)  # 16:9 in inches

_SIZES = {
    "paper": {"font": 8.5, "small": 8.0, "lw": 1.2, "ms": 4.5, "cap": 2.0},
    "slide": {"font": 15.0, "small": 14.0, "lw": 2.6, "ms": 10.0, "cap": 4.0},
}

_fonts_registered = False


def sizes(variant: Variant) -> dict[str, float]:
    return _SIZES[variant]


def register_fonts() -> str:
    """Register the local Plus Jakarta Sans files; fall back to DejaVu Sans."""
    global _fonts_registered
    if not _fonts_registered:
        for f in FONT_DIR.glob("PlusJakartaSans-*.ttf"):
            font_manager.fontManager.addfont(str(f))
        _fonts_registered = True
    names = {f.name for f in font_manager.fontManager.ttflist}
    return FONT_FAMILY if FONT_FAMILY in names else "DejaVu Sans"


def apply(variant: Variant) -> None:
    """Set rcParams for one variant. Call before creating a figure."""
    s = _SIZES[variant]
    family = register_fonts()
    mpl.rcdefaults()
    mpl.rcParams.update(
        {
            "font.family": [family, "DejaVu Sans"],
            "font.size": s["font"],
            "axes.titlesize": s["font"],
            "axes.labelsize": s["font"],
            "xtick.labelsize": s["small"],
            "ytick.labelsize": s["small"],
            "legend.fontsize": s["small"],
            "legend.frameon": False,
            "axes.edgecolor": GRAY,
            "axes.labelcolor": INK,
            "text.color": INK,
            "xtick.color": GRAY,
            "ytick.color": GRAY,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.linewidth": 0.8 if variant == "paper" else 1.4,
            "axes.grid": True,
            "grid.color": HAIR,
            "grid.linewidth": 0.5 if variant == "paper" else 1.0,
            "axes.axisbelow": True,
            "lines.linewidth": s["lw"],
            "lines.markersize": s["ms"],
            "figure.facecolor": BG,
            "axes.facecolor": BG,
            "savefig.facecolor": BG,
            "axes.unicode_minus": False,
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
            "svg.fonttype": "path",
            "svg.hashsalt": "rentfriends-viz",
        }
    )


def new_figure(
    variant: Variant,
    width: Literal["full", "half"] = "full",
    height_in: float | None = None,
    **subplots_kw,
):
    """Create ``(fig, ax_or_axes)`` at the final size of the variant."""
    apply(variant)
    if variant == "paper":
        w = PAPER_FULL_W if width == "full" else PAPER_HALF_W
        h = height_in if height_in is not None else w * 0.62
        figsize = (w, h)
    else:
        figsize = SLIDE_SIZE
    return plt.subplots(figsize=figsize, **subplots_kw)


def add_title(fig: Figure, variant: Variant, text: str) -> None:
    """Slide: one-sentence message title. Paper: no title (the caption lives in LaTeX)."""
    if variant == "slide":
        fig.suptitle(text, x=0.01, ha="left", fontsize=22, fontweight="bold", y=0.985)


def footnote(fig: Figure, variant: Variant, text: str) -> None:
    """Short source/version line under the plot (slide only; paper puts it in the caption)."""
    if variant == "slide":
        fig.text(
            0.01, 0.012, text, ha="left", va="bottom", fontsize=_SIZES[variant]["small"], color=GRAY
        )


# --- Polish number formatting -------------------------------------------------------------
def pl(x: float, nd: int = 1, sign: bool = False) -> str:
    """Decimal comma; proper minus sign in text."""
    t = f"{x:+.{nd}f}" if sign else f"{x:.{nd}f}"
    return t.replace("-", "−").replace(".", ",")


def pl_int(x: float) -> str:
    """Integer with a non-breaking space as thousands separator."""
    return f"{int(round(x)):,}".replace(",", " ")


def decimal_comma(ax, axis: str = "y", nd: int | None = None) -> None:
    """Show decimal commas on tick labels."""

    def fmt(v, _pos):
        txt = f"{v:g}" if nd is None else f"{v:.{nd}f}"
        return txt.replace("-", "−").replace(".", ",")

    target = ax.yaxis if axis == "y" else ax.xaxis
    target.set_major_formatter(FuncFormatter(fmt))


def percent_axis(ax, axis: str = "y", nd: int = 0) -> None:
    """Axis in percent for values given as fractions or as percent? -> values must be percent."""

    def fmt(v, _pos):
        return f"{v:.{nd}f}".replace(".", ",") + "%"

    (ax.yaxis if axis == "y" else ax.xaxis).set_major_formatter(FuncFormatter(fmt))


def or_axis(
    ax, lo: float, hi: float, axis: str = "x", ticks: Iterable[float] | None = None
) -> None:
    """Logarithmic odds-ratio axis with a reference line at 1. Never contains zero."""
    if lo <= 0:
        raise ValueError("OR axis cannot include zero")
    ticks = [t for t in (ticks or (0.25, 0.35, 0.5, 0.7, 1, 1.4, 2, 3, 4)) if lo <= t <= hi]
    if axis == "x":
        ax.set_xscale("log")
        ax.set_xlim(lo, hi)
        ax.axvline(1.0, color=GRAY, ls="--", lw=_ref_lw(), zorder=1)
        ax.set_xticks(ticks, [f"{t:g}".replace(".", ",") for t in ticks])
        ax.xaxis.set_minor_formatter(FuncFormatter(lambda *_: ""))
    else:
        ax.set_yscale("log")
        ax.set_ylim(lo, hi)
        ax.axhline(1.0, color=GRAY, ls="--", lw=_ref_lw(), zorder=1)
        ax.set_yticks(ticks, [f"{t:g}".replace(".", ",") for t in ticks])
        ax.yaxis.set_minor_formatter(FuncFormatter(lambda *_: ""))


def _ref_lw() -> float:
    return 1.0 if mpl.rcParams["font.size"] < 12 else 2.0


def truncated_axis_note(ax, text: str = "oś obcięta") -> None:
    """Explicit annotation required when a point plot does not start at zero."""
    ax.annotate(
        text,
        xy=(0.0, 0.0),
        xycoords="axes fraction",
        xytext=(2, -26 if mpl.rcParams["font.size"] > 12 else -20),
        textcoords="offset points",
        fontsize=mpl.rcParams["xtick.labelsize"],
        color=GRAY,
        style="italic",
        annotation_clip=False,
    )


# --- privacy and data snapshots -----------------------------------------------------------
MIN_CELL = 5
_FORBIDDEN_KEYS = {"bio", "user_key", "target_user_key"}


def mask_small(n: int | float, minimum: int = MIN_CELL) -> bool:
    """True if a cell must be suppressed (count below ``minimum``)."""
    return n < minimum


def _check_keys(obj, path: str = "") -> None:
    if isinstance(obj, dict):
        for k, v in obj.items():
            if str(k).lower() in _FORBIDDEN_KEYS:
                raise ValueError(f"forbidden key {k!r} at {path or '/'}")
            _check_keys(v, f"{path}/{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            _check_keys(v, f"{path}[{i}]")


def _jsonable(o):
    if isinstance(o, np.generic):
        return o.item()
    if isinstance(o, np.ndarray):
        return o.tolist()
    raise TypeError(f"not serialisable: {type(o)}")


def write_data(fig_id: str, payload: dict, out_dir: Path | None = None) -> Path:
    """Write the aggregates behind a figure to ``reports/figures/data/F{n}.json``."""
    _check_keys(payload)
    d = (out_dir or FIG_DIR) / "data"
    d.mkdir(parents=True, exist_ok=True)
    path = d / f"{fig_id}.json"
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2, default=_jsonable) + "\n")
    return path


def save(fig: Figure, name: str, variant: Variant, out_dir: Path | None = None) -> list[Path]:
    """Save pdf, svg and 300-dpi png to ``reports/figures/{variant}/{name}.*``."""
    d = (out_dir or FIG_DIR) / variant
    d.mkdir(parents=True, exist_ok=True)
    paths = []
    for ext in ("pdf", "svg", "png"):
        p = d / f"{name}.{ext}"
        meta = {
            "pdf": {"CreationDate": None, "Creator": "rentfriends.viz"},
            "svg": {"Date": None},
        }.get(ext)
        fig.savefig(p, dpi=300 if ext == "png" else None, bbox_inches=None, metadata=meta)
        paths.append(p)
    plt.close(fig)
    return paths


# --- colour-vision simulation (Machado et al. 2009, severity 1.0) --------------------------
_CVD = {
    "deuteranopia": np.array(
        [
            [0.367322, 0.860646, -0.227968],
            [0.280085, 0.672501, 0.047413],
            [-0.011820, 0.042940, 0.968881],
        ]
    ),
    "protanopia": np.array(
        [
            [0.152286, 1.052583, -0.204868],
            [0.114503, 0.786281, 0.099216],
            [-0.003882, -0.048116, 1.051998],
        ]
    ),
}


def _to_linear(c: np.ndarray) -> np.ndarray:
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def _to_srgb(c: np.ndarray) -> np.ndarray:
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def simulate(rgb: np.ndarray, kind: str) -> np.ndarray:
    """Transform an sRGB image/array (last axis = 3, floats 0-1) for ``kind``.

    kind: ``gray`` (luminance), ``deuteranopia`` or ``protanopia``.
    """
    lin = _to_linear(rgb[..., :3])
    if kind == "gray":
        y = lin @ np.array([0.2126, 0.7152, 0.0722])
        return np.repeat(_to_srgb(y)[..., None], 3, axis=-1)
    out = lin @ _CVD[kind].T
    return _to_srgb(out)


def style_check(path: Path | None = None) -> Path:
    """Palette swatch sheet: normal, grayscale, deuteranopia, protanopia."""
    from matplotlib.colors import to_rgb

    apply("paper")
    path = path or FIG_DIR / "style_check.png"
    cols = [
        ("fiolet (seria 1)", PURPLE_INK),
        ("niebieski (seria 2)", BLUE),
        ("szary (seria 3)", GRAY),
        ("koral (seria 4)", CORAL),
    ]
    rows = [
        ("normalnie", None),
        ("skala szarości", "gray"),
        ("deuteranopia", "deuteranopia"),
        ("protanopia", "protanopia"),
    ]
    fig, axes = plt.subplots(len(rows), 1, figsize=(PAPER_FULL_W, 4.6), sharex=True)
    x = np.arange(len(cols))
    for ax, (label, kind) in zip(axes, rows, strict=True):
        ax.set_ylim(0, 1)
        ax.set_xlim(-0.6, len(cols) - 0.4)
        ax.set_yticks([])
        ax.set_xticks([])
        ax.grid(False)
        ax.set_ylabel(label, rotation=0, ha="right", va="center", fontsize=8)
        for sp in ax.spines.values():
            sp.set_visible(False)
        for i, (_name, hexc) in enumerate(cols):
            rgb = np.array(to_rgb(hexc))
            show = rgb if kind is None else simulate(rgb, kind)
            sty = SERIES[i]
            ax.plot([i - 0.38, i + 0.38], [0.5, 0.5], color=show, ls=sty["ls"], lw=2.2)
            ax.plot(
                [i], [0.5], color=show, marker=sty["marker"], ms=9, mec="white", mew=0.8, ls="none"
            )
            ax.text(
                i,
                0.1,
                "#" + "".join(f"{int(round(v * 255)):02X}" for v in show),
                ha="center",
                fontsize=6.5,
                color=GRAY,
            )
    axes[-1].set_xticks(x, [c[0] for c in cols], fontsize=7.5)
    fig.suptitle(
        "Próbnik palety: kolor + kształt znacznika + styl linii",
        x=0.01,
        ha="left",
        fontsize=9,
        fontweight="bold",
    )
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=200)
    plt.close(fig)
    return path
