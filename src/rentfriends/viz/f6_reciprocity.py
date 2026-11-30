# ruff: noqa: E501
"""F6: observed vs expected matches in pairs with both decisions (graph stream (b)).
Reads `reports/graph/numbers.json` (results_b). The 5 chance-bins are not stored on disk -> two bars only."""

from __future__ import annotations

from . import sources as src
from . import style as st

FIG_ID = "F6"
NAME = "F6_reciprocity_vs_propensity"
SOURCE = "reports/graph/numbers.json (results_b)"
TITLE = "Matchy jest więcej, niż wynika z niezależnych propensji (eksploracyjnie)"


def load() -> dict:
    b = src.json_file("reports/graph/numbers.json")["results_b"]
    n = b["n_pairs"]
    return {
        "n_pairs": n,
        "observed": b["observed_matches"],
        "expected": b["expected_matches"],
        "observed_share_pct": b["observed_matches"] / n * 100,
        "expected_share_pct": b["expected_matches"] / n * 100,
        "excess": b["observed_matches"] - b["expected_matches"],
        "ratio": b["ratio_obs_exp"],
        "ratio_lo": b["bootstrap_ci_lo"],
        "ratio_hi": b["bootstrap_ci_hi"],
        "ci": "95%, node bootstrap; nie obejmuje niepewności p̂",
        "expected_from": "M1 w cross-fittingu, p̂_AB·p̂_BA po parach",
        "bins": "brak (5 koszyków szansy nie leży na dysku)",
        "data_version": "v0",
        "status": "eksploracyjne (brak kryterium w prereg)",
        "source": SOURCE,
    }


def draw(data: dict, variant: st.Variant):
    s = st.sizes(variant)
    fig, ax = st.new_figure(variant, "full", height_in=2.7)
    obs, exp = data["observed"], data["expected"]
    ax.bar(
        0, exp, width=0.55, facecolor="white", edgecolor=st.GRAY, hatch="///", lw=s["lw"], zorder=2
    )
    ax.bar(1, obs, width=0.55, color=st.PURPLE_INK, zorder=2)
    ax.text(
        0,
        exp + 12,
        f"{st.pl(exp)}\n({st.pl(data['expected_share_pct'])}% par)",
        ha="center",
        va="bottom",
        fontsize=s["small"],
    )
    ax.text(
        1,
        obs + 12,
        f"{st.pl_int(obs)}\n({st.pl(data['observed_share_pct'])}% par)",
        ha="center",
        va="bottom",
        fontsize=s["small"],
    )
    ax.axhline(exp, color=st.GRAY, ls="--", lw=s["lw"] * 0.6, xmin=0.0, xmax=0.8, zorder=1)
    ax.set_ylim(0, 700)
    ax.set_xlim(-0.55, 1.85)
    ax.set_xticks([0, 1], ["oczekiwane\nprzy niezależności", "obserwowane"])
    ax.grid(axis="x", visible=False)
    ax.set_ylabel(f"Matche w {st.pl_int(data['n_pairs'])} parach")
    ax.annotate(
        "",
        xy=(1.42, obs),
        xytext=(1.42, exp),
        arrowprops={
            "arrowstyle": "<->",
            "color": st.INK,
            "lw": s["lw"] * 0.6,
            "shrinkA": 0,
            "shrinkB": 0,
        },
    )
    ax.text(
        1.47,
        (obs + exp) / 2,
        f"stosunek\n{st.pl(data['ratio'], 3)}\n[{st.pl(data['ratio_lo'], 3)}; {st.pl(data['ratio_hi'], 3)}]",
        ha="left",
        va="center",
        fontsize=s["small"],
    )
    if variant == "paper":
        fig.subplots_adjust(left=0.12, right=0.99, top=0.97, bottom=0.2)
    else:
        fig.subplots_adjust(left=0.09, right=0.98, top=0.84, bottom=0.17)
        st.add_title(fig, variant, TITLE)
        st.footnote(
            fig,
            variant,
            "Stosunek z 95% CI (node bootstrap; CI nie obejmuje niepewności p̂). Oczekiwane z M1 w cross-fittingu. Eksploracyjne. Dane: v0.",
        )
    return fig


def build(variant: st.Variant, write: bool = True):
    data = load()
    fig = draw(data, variant)
    paths = st.save(fig, NAME, variant)
    if write:
        st.write_data(FIG_ID, {"figure": FIG_ID, **data})
    return paths, data
