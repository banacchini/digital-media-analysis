# ruff: noqa: E501
"""F2: right-swipe rate by sender sex x receiver sex (H2 cache `z1_matrix`, bootstrap CI over senders).
Sex 'O' is not plotted (counts only in the data snapshot and in the caption)."""

from __future__ import annotations

from . import sources as src
from . import style as st

FIG_ID = "F2"
NAME = "F2_sex_pair"
SOURCE = "data/interim/h2/z1_matrix-*.pkl"
TITLE = "Profile kobiet dostają wyższą stawkę prawych swipe'ów od obu grup nadawców"

SEXES = ["F", "M"]
SERIES = [
    ("F", "odbiorca: kobieta (F)", st.PURPLE_INK, "o", "-"),
    ("M", "odbiorca: mężczyzna (M)", st.BLUE, "s", "--"),
]


def load() -> dict:
    m = src.h2("z1_matrix")
    cells = {}
    for _, r in m.iterrows():
        if r.sender_sex in SEXES and r.receiver_sex in SEXES:
            if st.mask_small(r.n) or st.mask_small(r.k):
                raise ValueError("cell below minimum count")
            cells[f"{r.sender_sex}->{r.receiver_sex}"] = {
                "n_swipes": int(r.n),
                "k_right": int(r.k),
                "rate_pct": float(r.rate * 100),
                "ci_lo_pct": float(r.ci_low * 100),
                "ci_hi_pct": float(r.ci_high * 100),
            }
    gaps = {
        s: cells[f"{s}->F"]["rate_pct"] - cells[f"{s}->M"]["rate_pct"] for s in SEXES
    }  # receiver F minus receiver M, per sender sex
    n_fm = sum(c["n_swipes"] for c in cells.values())
    k_fm = sum(c["k_right"] for c in cells.values())
    o = m[(m.sender_sex == "O") | (m.receiver_sex == "O")]
    return {
        "cells": cells,
        "gaps_pp": gaps,
        "base_rate_pct": k_fm / n_fm * 100,
        "n_swipes_FM": int(n_fm),
        "n_swipes_O_excluded": int(o["n"].sum()),
        "weighting": "stawki ważone swipe'ami (odsetek = prawe / wszystkie swipe'y w komórce)",
        "ci": "95%, bootstrap po nadawcach",
        "data_version": "v1",
        "status": "eksploracyjne (macierz widziana przed sformułowaniem H2)",
        "source": SOURCE,
    }


def draw(data: dict, variant: st.Variant):
    s = st.sizes(variant)
    fig, ax = st.new_figure(variant, "full", height_in=3.0)
    cells = data["cells"]
    xs = {"F": 0.0, "M": 1.0}
    off = 0.06
    ax.axhline(data["base_rate_pct"], color=st.GRAY, ls=(0, (1, 2)), lw=s["lw"] * 0.7, zorder=1)
    ax.text(
        1.78,
        data["base_rate_pct"] + 0.6,
        f"średnia F/M: {st.pl(data['base_rate_pct'])}%",
        ha="right",
        va="bottom",
        fontsize=s["small"],
        color=st.GRAY,
    )
    for rs, label, col, mk, ls in SERIES:
        yy = [cells[f"{snd}->{rs}"]["rate_pct"] for snd in SEXES]
        lo = [cells[f"{snd}->{rs}"]["ci_lo_pct"] for snd in SEXES]
        hi = [cells[f"{snd}->{rs}"]["ci_hi_pct"] for snd in SEXES]
        xv = [xs[x] for x in SEXES]
        ax.errorbar(
            xv,
            yy,
            yerr=[
                [a - b for a, b in zip(yy, lo, strict=True)],
                [b - a for a, b in zip(yy, hi, strict=True)],
            ],
            color=col,
            marker=mk,
            ls=ls,
            lw=s["lw"],
            ms=s["ms"] * 1.4,
            capsize=s["cap"],
            mec="white",
            mew=0.8,
            label=label,
            zorder=3,
        )
        # inner-side value labels (between the two lines)
        for snd, y in zip(SEXES, yy, strict=True):
            left = snd == "M"
            dy = -2.6 if rs == "F" else 3.4
            ax.text(
                xs[snd] + (-off if left else off),
                y + dy,
                st.pl(y),
                ha="right" if left else "left",
                va="center",
                fontsize=s["small"],
            )
    # gap brackets on the outer side
    for snd in SEXES:
        y1 = cells[f"{snd}->F"]["rate_pct"]
        y0 = cells[f"{snd}->M"]["rate_pct"]
        xb = xs[snd] + (-0.2 if snd == "F" else 0.2)
        ax.annotate(
            "",
            xy=(xb, y1),
            xytext=(xb, y0),
            arrowprops={
                "arrowstyle": "<->",
                "color": st.INK,
                "lw": s["lw"] * 0.6,
                "shrinkA": 0,
                "shrinkB": 0,
            },
        )
        ax.text(
            xb + (-0.04 if snd == "F" else 0.04),
            (y1 + y0) / 2,
            f"luka {st.pl(data['gaps_pp'][snd])} p.p.",
            ha="right" if snd == "F" else "left",
            va="center",
            fontsize=s["small"],
        )
    ax.set_xlim(-0.95, 1.8)
    ax.set_ylim(0, 38)
    ax.set_xticks([0, 1], ["nadawca: kobieta (F)", "nadawca: mężczyzna (M)"])
    ax.grid(axis="x", visible=False)
    st.percent_axis(ax, "y")
    ax.set_ylabel("Prawe swipe'y (%)")
    ax.legend(loc="upper left", bbox_to_anchor=(0.0, 1.0), handlelength=2.6)
    if variant == "paper":
        fig.subplots_adjust(left=0.1, right=0.98, top=0.97, bottom=0.12)
    else:
        fig.subplots_adjust(left=0.08, right=0.98, top=0.84, bottom=0.14)
        st.add_title(fig, variant, TITLE)
        st.footnote(
            fig,
            variant,
            f"N = {st.pl_int(data['n_swipes_FM'])} swipe'y (bez płci O: {st.pl_int(data['n_swipes_O_excluded'])}); przedziały 95%, bootstrap po nadawcach; stawki ważone swipe'ami; eksploracyjne. Dane: v1.",
        )
    return fig


def build(variant: st.Variant, write: bool = True):
    data = load()
    fig = draw(data, variant)
    paths = st.save(fig, NAME, variant)
    if write:
        st.write_data(FIG_ID, {"figure": FIG_ID, **data})
    return paths, data
