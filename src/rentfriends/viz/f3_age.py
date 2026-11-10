# ruff: noqa: E501
"""F3: direction of the age difference. (a) right-swipe rate of 18-20 senders by receiver band
difference (H2 cache `z2_matrix`, bootstrap CI over senders); (b) forest of OR with controls
(H2 cache `z2_bridge`, step 4; pooled logit, two-way clustered SE)."""

from __future__ import annotations

import numpy as np

from . import sources as src
from . import style as st

FIG_ID = "F3"
NAME = "F3_age_direction"
SOURCE = (
    "data/interim/h2/z2_matrix-*.pkl, data/interim/h2/z2_bridge-*.pkl; "
    "kontrola: data/interim/h1_notebook/<sha12>/age_res.pkl"
)
TITLE = "Im starszy odbiorca względem nadawcy, tym niższa stawka prawych swipe'ów"

BANDS = ["18-20", "21-23", "24-26", "27+"]
FOREST = [
    ("older_by_1", "starszy o 1", "o", st.PURPLE_INK),
    ("older_by_2plus", "starszy o 2+", "o", st.PURPLE_INK),
    ("younger_by_1", "młodszy o 1", "s", st.BLUE),
]


def load() -> dict:
    m = src.h2("z2_matrix")
    m = m[m.sender_band == "18-20"].set_index("receiver_band").loc[BANDS]
    if m["suppressed"].any() or (m["n_senders"] < st.MIN_CELL).any():
        raise ValueError("suppressed cell in panel a")
    rows_a = [
        {
            "diff_bands": i,
            "receiver_band": b,
            "n_swipes": int(r.n),
            "n_senders": int(r.n_senders),
            "k_right": int(r.k),
            "rate_pct": float(r.rate * 100),
            "ci_lo_pct": float(r.ci_low * 100),
            "ci_hi_pct": float(r.ci_high * 100),
        }
        for i, (b, r) in enumerate(m.iterrows())
    ]
    # cross-check with the H1 notebook cache (age_res) for the same four cells
    h1c = src.h1("age_res")["cells"]
    h1c = h1c[h1c.age_band_sender == "18-20"].set_index("age_band_diff").loc[[0, 1, 2, 3]]
    max_diff_pp = float(
        np.max(np.abs(h1c["rate"].to_numpy() * 100 - [r["rate_pct"] for r in rows_a]))
    )
    cells = src.h1("age_res")["cells"]
    n_h1_cells = int(cells["n"].sum())
    base_rate = float(cells["k"].sum() / cells["n"].sum() * 100)

    br = src.h2("z2_bridge")
    s4 = br[br.step.str.startswith("4")]
    s1 = br[br.step.str.startswith("1")]
    rows_b = []
    for term, label, _mk, _col in FOREST:
        r = s4[s4.term == term].iloc[0]
        rows_b.append(
            {
                "term": term,
                "label": label,
                "or": float(r["or"]),
                "lo": float(r.or_lo),
                "hi": float(r.or_hi),
            }
        )
    return {
        "panel_a": {
            "sender_band": "18-20",
            "rows": rows_a,
            "base_rate_pct": base_rate,
            "n_age_res_cells": n_h1_cells,
            "max_diff_vs_age_res_pp": max_diff_pp,
            "ci": "bootstrap po nadawcach (cache H2)",
        },
        "panel_b": {
            "rows": rows_b,
            "n": int(s4["n"].iloc[0]),
            "n_h1_sample": int(s1["n"].iloc[0]),
            "estimator": "pooled logit, SE klastrowane dwustronnie (nadawca, odbiorca); kontrole: para płci, miasto",
            "step": str(s4["step"].iloc[0]),
        },
        "data_version": "v1",
        "status": "post hoc (audyt); specyfikacja wieku z karty M1",
        "source": SOURCE,
    }


def _panel_a(ax, data, variant, s):
    pa = data["panel_a"]
    rows = pa["rows"]
    x = np.arange(len(rows))
    y = np.array([r["rate_pct"] for r in rows])
    lo = np.array([r["ci_lo_pct"] for r in rows])
    hi = np.array([r["ci_hi_pct"] for r in rows])
    ax.axhline(pa["base_rate_pct"], color=st.GRAY, ls="--", lw=s["lw"] * 0.7, zorder=1)
    ax.text(
        x[-1] + 0.45,
        pa["base_rate_pct"] + 0.5,
        f"cała próba: {st.pl(pa['base_rate_pct'])}%",
        ha="right",
        va="bottom",
        fontsize=s["small"],
        color=st.GRAY,
    )
    ax.errorbar(
        x,
        y,
        yerr=[y - lo, hi - y],
        fmt="o-",
        color=st.PURPLE_INK,
        lw=s["lw"],
        ms=s["ms"] * 1.3,
        capsize=s["cap"],
        mec="white",
        mew=0.8,
        zorder=3,
    )
    for xi, yi in zip(x, y, strict=True):
        ax.text(
            xi + 0.13,
            yi + (1.8 if variant == "paper" else 2.2),
            st.pl(yi),
            fontsize=s["small"],
            ha="left",
            va="bottom",
            color=st.INK,
        )
    # no younger receivers: ceiling of the 18-20 band
    ax.axvspan(-1.05, -0.45, ymin=0, ymax=1, facecolor="none", edgecolor=st.HAIR, hatch="///", lw=0)
    ax.text(
        -0.75,
        0.5 * 30,
        "brak młodszych\nodbiorców\n(sufit 18–20)",
        rotation=90,
        ha="center",
        va="center",
        fontsize=s["small"],
        color=st.GRAY,
        bbox={"fc": "white", "ec": "none", "pad": 1.5},
    )
    ax.set_xlim(-1.05, len(rows) - 0.4)
    ax.set_ylim(0, 30)
    ax.set_xticks(
        x,
        ["to samo\npasmo", "starszy\no 1", "starszy\no 2", "starszy\no 3"],
    )
    st.percent_axis(ax, "y")
    ax.set_ylabel("Prawe swipe'y (%)")
    ax.set_xlabel("Różnica pasm: odbiorca − nadawca\n(nadawcy z pasma 18–20)")
    ax.grid(axis="x", visible=False)


def _panel_b(ax, data, variant, s):
    rows = data["panel_b"]["rows"]
    n = len(rows)
    for i, (r, (_t, _l, mk, col)) in enumerate(zip(rows, FOREST, strict=True)):
        y = n - 1 - i
        ax.errorbar(
            r["or"],
            y,
            xerr=[[r["or"] - r["lo"]], [r["hi"] - r["or"]]],
            fmt=mk,
            color=col,
            lw=s["lw"],
            ms=s["ms"] * 1.3,
            capsize=s["cap"],
            mec="white",
            mew=0.8,
            zorder=3,
        )
        ax.text(
            1.04,
            y,
            f"{st.pl(r['or'], 2)} [{st.pl(r['lo'], 2)}; {st.pl(r['hi'], 2)}]",
            va="center",
            ha="left",
            fontsize=s["small"],
            transform=ax.get_yaxis_transform(),
            clip_on=False,
        )
    st.or_axis(ax, 0.25, 1.5, ticks=(0.25, 0.5, 0.7, 1, 1.4))
    ax.set_ylim(-0.6, n - 0.4)
    ax.set_yticks([n - 1 - i for i in range(n)], [r["label"] for r in rows])
    ax.tick_params(axis="y", length=0, labelcolor=st.INK)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("OR (skala log),\nz kontrolami")


def draw(data: dict, variant: st.Variant):
    import matplotlib.pyplot as plt

    st.apply(variant)
    s = st.sizes(variant)
    if variant == "paper":
        fig = plt.figure(figsize=(st.PAPER_FULL_W, 2.9))
        axa = fig.add_axes((0.085, 0.29, 0.36, 0.64))
        axb = fig.add_axes((0.585, 0.29, 0.21, 0.64))
        fig.text(0.0, 0.99, "a", fontweight="bold", fontsize=s["font"] + 1, va="top")
        fig.text(0.47, 0.99, "b", fontweight="bold", fontsize=s["font"] + 1, va="top")
    else:
        fig = plt.figure(figsize=st.SLIDE_SIZE)
        axa = fig.add_axes((0.07, 0.25, 0.39, 0.55))
        axb = fig.add_axes((0.585, 0.25, 0.22, 0.55))
        fig.text(0.005, 0.9, "a", fontweight="bold", fontsize=s["font"] + 2, va="top")
        fig.text(0.5, 0.9, "b", fontweight="bold", fontsize=s["font"] + 2, va="top")
        st.add_title(fig, variant, TITLE)
        st.footnote(
            fig,
            variant,
            f"N = {st.pl_int(data['panel_b']['n'])} swipe'y; (b) pooled logit, SE klastrowane dwustronnie; status: post hoc (audyt). Dane: v1.",
        )
    _panel_a(axa, data, variant, s)
    _panel_b(axb, data, variant, s)
    return fig


def build(variant: st.Variant, write: bool = True):
    data = load()
    fig = draw(data, variant)
    paths = st.save(fig, NAME, variant)
    if write:
        st.write_data(FIG_ID, {"figure": FIG_ID, **data})
    return paths, data
