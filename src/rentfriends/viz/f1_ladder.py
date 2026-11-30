# ruff: noqa: E501
"""F1: model ladder of the graph stream (logLoss, protocol P1). Reads `reports/graph/numbers.json`."""

from __future__ import annotations

import json

from . import style as st

FIG_ID = "F1"
NAME = "F1_model_ladder"
SOURCE = "reports/graph/numbers.json (results_a, funnel)"

ROWS = [
    ("naive", "Naiwny", "stała = odsetek prawych", "^", st.GRAY),
    ("M0", "M0", "cechy pary", "s", st.BLUE),
    ("M1", "M1", "+ propensje nadawcy i odbiorcy", "o", st.PURPLE_INK),
    ("M2", "M2", "+ interakcja nadawca×odbiorca", "D", st.PURPLE_INK),
    ("M3", "M3", "LightGCN", "P", st.PURPLE_INK),
]
STEPS = [("M0", "M1"), ("M1", "M2"), ("M2", "M3")]
TITLE = "Przewidywalność prawego swipe'a siedzi w propensjach węzłów, nie w cechach pary"


def load() -> dict:
    d = json.loads((st.REPO / "reports" / "graph" / "numbers.json").read_text())
    ra = d["results_a"]
    names = ra["model_names"]  # M0..M4; M4 == M1 (withdrawn) is not used
    ll = dict(zip(names, ra["logloss_p1"], strict=True))
    values = {"naive": ra["baseline_logloss"], **{k: ll[k] for k in ("M0", "M1", "M2", "M3")}}
    steps = {f"{a}->{b}": values[b] - values[a] for a, b in STEPS}
    return {
        "metric": "logLoss (mniej = lepiej)",
        "protocol": "P1 (transduktywny, znani nadawcy)",
        "n": d["funnel"]["after_complete_case"],
        "data_version": "v0",
        "ci": "brak",
        "p2": "brak dla drabiny",
        "values": values,
        "steps": steps,
        "excluded": "M4 (identyczny z M1, wycofany)",
        "source": SOURCE,
    }


def draw(data: dict, variant: st.Variant):
    s = st.sizes(variant)
    fig, ax = st.new_figure(variant, "full", height_in=2.7)
    n = len(ROWS)
    ypos = {key: n - 1 - i for i, (key, *_rest) in enumerate(ROWS)}
    xlo, xhi = 0.24, 0.56

    for key, _lab, _sub, mk, col in ROWS:
        v = data["values"][key]
        ax.plot([xlo, v], [ypos[key]] * 2, color=st.HAIR, lw=s["lw"] * 0.6, zorder=1)
        ax.plot(
            v,
            ypos[key],
            ls="none",
            marker=mk,
            color=col,
            ms=s["ms"] * 1.5,
            mec="white",
            mew=0.8,
            zorder=3,
        )
        left = key == "M0"
        ax.text(
            v + (-0.007 if left else 0.007),
            ypos[key],
            st.pl(v, 4),
            va="center",
            ha="right" if left else "left",
            fontsize=s["small"],
            color=st.INK,
        )
    # reference: naive logLoss
    ax.axvline(data["values"]["naive"], color=st.GRAY, ls="--", lw=s["lw"] * 0.7, zorder=0)

    for a, b in STEPS:
        ymid = (ypos[a] + ypos[b]) / 2
        delta = data["steps"][f"{a}->{b}"]
        ax.text(
            0.495,
            ymid,
            f"{a}→{b}: {st.pl(delta, 4)}",
            ha="right",
            va="center",
            fontsize=s["small"],
            color=st.INK,
            bbox={"fc": "white", "ec": "none", "pad": 1.5},
            zorder=4,
        )

    ax.set_ylim(-0.6, n - 0.4)
    ax.set_xlim(xlo, xhi)
    ax.set_yticks([ypos[r[0]] for r in ROWS], [f"{r[1]}\n{r[2]}" for r in ROWS])
    ax.tick_params(axis="y", length=0, labelcolor=st.INK)
    ax.grid(False)
    ax.grid(axis="x")
    ax.set_xlabel("logLoss, protokół P1 (mniej = lepiej); oś obcięta, bez przedziałów ufności")
    st.decimal_comma(ax, "x")
    ax.set_xticks([0.25, 0.30, 0.35, 0.40, 0.45, 0.50, 0.55])
    st.decimal_comma(ax, "x", nd=2)

    if variant == "paper":
        fig.subplots_adjust(left=0.33, right=0.97, top=0.97, bottom=0.2)
    else:
        fig.subplots_adjust(left=0.27, right=0.97, top=0.84, bottom=0.17)
        st.add_title(fig, variant, TITLE)
        st.footnote(
            fig,
            variant,
            f"P1, N = {st.pl_int(data['n'])}; brak CI i brak P2; AUC 0,90 pochodzi z P1 i nie oznacza trafności dla nowego użytkownika. Dane: v0.",
        )
    return fig


def build(variant: st.Variant, write: bool = True):
    data = load()
    fig = draw(data, variant)
    paths = st.save(fig, NAME, variant)
    if write:
        st.write_data(FIG_ID, {"figure": FIG_ID, "note": "z numbers.json", **data})
    return paths, data
