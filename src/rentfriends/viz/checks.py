"""Control values from the specs vs numbers freshly read from the cache/JSON.

Control values are *only* used for comparison; figures never take numbers from here.
When cache and control differ beyond rounding, the cache wins and the difference is reported.
"""

from __future__ import annotations

import importlib
import json
from dataclasses import dataclass

from . import style as st


@dataclass
class Check:
    fig: str
    label: str
    path: tuple  # keys into the loaded data dict
    control: float
    decimals: int  # control value precision (rounding of the cache value to this many digits)
    scale: float = 1.0  # multiply cache value before rounding (e.g. 100 for percent)
    tol: float | None = None  # absolute tolerance; default = half unit of the last control digit


MODULES = {
    "F1": "f1_ladder",
    "F2": "f2_sex",
    "F3": "f3_age",
    "F5": "f5_bio",
    "F6": "f6_reciprocity",
    # slide figures (derived values too): "<mod>:<loader>", saved as data/F{n}_slides.json
    "F1S": "slides:load_F1",
    "F2S": "slides:load_F2",
    "F3S": "slides:load_F3",
    "F5S": "slides:load_F5",
    "F6S": "slides:load_F6",
    "F7S": "slides:load_F7",
}

CHECKS: list[Check] = [
    Check("F1", "naiwny", ("values", "naive"), 0.5101, 4),
    Check("F1", "M0", ("values", "M0"), 0.4987, 4),
    Check("F1", "M1", ("values", "M1"), 0.3160, 4),
    Check("F1", "M2", ("values", "M2"), 0.2801, 4),
    Check("F1", "M3", ("values", "M3"), 0.2765, 4),
    Check("F1", "krok M0->M1", ("steps", "M0->M1"), -0.1827, 4),
    Check("F1", "krok M1->M2", ("steps", "M1->M2"), -0.0359, 4),
    Check("F1", "krok M2->M3", ("steps", "M2->M3"), -0.0036, 4),
    Check("F3", "a: to samo pasmo (%)", ("panel_a", "rows", 0, "rate_pct"), 20.5, 1),
    Check("F3", "a: starszy o 1 (%)", ("panel_a", "rows", 1, "rate_pct"), 13.7, 1),
    Check("F3", "a: starszy o 2 (%)", ("panel_a", "rows", 2, "rate_pct"), 9.5, 1),
    Check("F3", "a: starszy o 3 (%)", ("panel_a", "rows", 3, "rate_pct"), 6.6, 1),
    Check(
        "F3", "a: różnica vs age_res (p.p.)", ("panel_a", "max_diff_vs_age_res_pp"), 0.0, 1, tol=0.1
    ),
    Check("F3", "b: starszy o 1 OR", ("panel_b", "rows", 0, "or"), 0.67, 2),
    Check("F3", "b: starszy o 1 lo", ("panel_b", "rows", 0, "lo"), 0.59, 2),
    Check("F3", "b: starszy o 1 hi", ("panel_b", "rows", 0, "hi"), 0.74, 2),
    Check("F3", "b: starszy o 2+ OR", ("panel_b", "rows", 1, "or"), 0.41, 2),
    Check("F3", "b: starszy o 2+ lo", ("panel_b", "rows", 1, "lo"), 0.33, 2),
    Check("F3", "b: starszy o 2+ hi", ("panel_b", "rows", 1, "hi"), 0.50, 2),
    Check("F3", "b: młodszy o 1 OR", ("panel_b", "rows", 2, "or"), 0.92, 2),
    Check("F3", "b: młodszy o 1 lo", ("panel_b", "rows", 2, "lo"), 0.82, 2),
    Check("F3", "b: młodszy o 1 hi", ("panel_b", "rows", 2, "hi"), 1.04, 2),
    Check("F2", "F->F %", ("cells", "F->F", "rate_pct"), 20.0, 1),
    Check("F2", "F->F lo", ("cells", "F->F", "ci_lo_pct"), 17.4, 1),
    Check("F2", "F->F hi", ("cells", "F->F", "ci_hi_pct"), 23.0, 1),
    Check("F2", "F->M %", ("cells", "F->M", "rate_pct"), 8.5, 1),
    Check("F2", "F->M lo", ("cells", "F->M", "ci_lo_pct"), 6.2, 1),
    Check("F2", "F->M hi", ("cells", "F->M", "ci_hi_pct"), 11.1, 1),
    Check("F2", "M->F %", ("cells", "M->F", "rate_pct"), 29.6, 1),
    Check("F2", "M->F lo", ("cells", "M->F", "ci_lo_pct"), 24.8, 1),
    Check("F2", "M->F hi", ("cells", "M->F", "ci_hi_pct"), 34.5, 1),
    Check("F2", "M->M %", ("cells", "M->M", "rate_pct"), 19.9, 1),
    Check("F2", "M->M lo", ("cells", "M->M", "ci_lo_pct"), 16.2, 1),
    Check("F2", "M->M hi", ("cells", "M->M", "ci_hi_pct"), 24.0, 1),
    Check("F2", "luka nadawca F (p.p.)", ("gaps_pp", "F"), 11.5, 1),
    Check("F2", "luka nadawca M (p.p.)", ("gaps_pp", "M"), 9.7, 1),
    Check("F5", "M1_lme4 OR", ("main", 0, "or"), 1.132, 3),
    Check("F5", "M1_lme4 lo", ("main", 0, "lo"), 1.028, 3),
    Check("F5", "M1_lme4 hi", ("main", 0, "hi"), 1.247, 3),
    Check("F5", "M2 OR", ("main", 1, "or"), 1.13, 3),
    Check("F5", "M2 lo", ("main", 1, "lo"), 1.044, 3),
    Check("F5", "M2 hi", ("main", 1, "hi"), 1.222, 3),
    Check("F5", "M3 OR", ("main", 2, "or"), 1.189, 3),
    Check("F5", "M3 lo", ("main", 2, "lo"), 1.07, 3),
    Check("F5", "M3 hi", ("main", 2, "hi"), 1.32, 3),
    Check("F5", "AME est (p.p.)", ("ame_pp", "est"), 1.90, 2),
    Check("F5", "AME lo", ("ame_pp", "lo"), 0.70, 2),
    Check("F5", "AME hi", ("ame_pp", "hi"), 3.11, 2),
    Check("F5", "margines lo", ("margin_or", 0), 0.905, 3),
    Check("F5", "margines hi", ("margin_or", 1), 1.105, 3),
    Check("F5", "S2a OR", ("sens", 1, "or"), 1.064, 3),
    Check("F5", "S2a lo", ("sens", 1, "lo"), 0.972, 3),
    Check("F5", "S2a hi", ("sens", 1, "hi"), 1.165, 3),
    Check("F5", "kontrola aktywności OR (≈)", ("sens", 8, "or"), 1.10, 2),
    Check("F5", "c: nadawcy F OR", ("sex_strata", "rows", 0, "or"), 1.259, 3),
    Check("F5", "c: nadawcy F lo", ("sex_strata", "rows", 0, "lo"), 1.133, 3),
    Check("F5", "c: nadawcy F hi", ("sex_strata", "rows", 0, "hi"), 1.399, 3),
    Check("F5", "c: nadawcy M OR", ("sex_strata", "rows", 1, "or"), 1.031, 3),
    Check("F5", "c: nadawcy M lo", ("sex_strata", "rows", 1, "lo"), 0.937, 3),
    Check("F5", "c: nadawcy M hi", ("sex_strata", "rows", 1, "hi"), 1.134, 3),
    Check("F5", "c: p interakcji", ("sex_strata", "interaction", "p"), 0.020, 3),
    Check("F5", "c: n nadawców F", ("sex_strata", "rows", 0, "n_senders"), 871, 0),
    Check("F5", "c: n nadawców M", ("sex_strata", "rows", 1, "n_senders"), 659, 0),
    Check(
        "F5", "c: n nadawców O (pominięta)", ("sex_strata", "group_O_omitted", "n_senders"), 28, 0
    ),
    Check("F6", "pary", ("n_pairs",), 7715, 0),
    Check("F6", "obserwowane", ("observed",), 482, 0),
    Check("F6", "oczekiwane", ("expected",), 341.8, 1),
    Check("F6", "stosunek", ("ratio",), 1.410, 3),
    Check("F6", "stosunek lo", ("ratio_lo",), 1.268, 3),
    Check("F6", "stosunek hi", ("ratio_hi",), 1.544, 3),
    # --- slide figures: derived values and values shown on slides
    Check("F1S", "spadek M0", ("drops", "M0"), 0.011, 3),
    Check("F1S", "spadek M1", ("drops", "M1"), 0.194, 3),
    Check("F1S", "spadek M2", ("drops", "M2"), 0.230, 3),
    Check("F1S", "spadek M3", ("drops", "M3"), 0.234, 3),
    Check("F1S", "naiwny", ("naive",), 0.510, 3),
    Check("F1S", "iloraz M1/M0 (obliczony)", ("ratio_m1_vs_m0",), 17, 0),
    Check("F2S", "kropki F->F", ("dots", "F->F"), 20, 0),
    Check("F2S", "kropki F->M", ("dots", "F->M"), 9, 0),
    Check("F2S", "kropki M->F", ("dots", "M->F"), 30, 0),
    Check("F2S", "kropki M->M", ("dots", "M->M"), 20, 0),
    Check("F2S", "luka F (p.p.)", ("gaps_pp", "F"), 11.5, 1),
    Check("F2S", "luka M (p.p.)", ("gaps_pp", "M"), 9.7, 1),
    Check("F3S", "18–20→18–20 (%)", ("panel_a_row", 0, "rate_pct"), 20.5, 1),
    Check("F3S", "18–20→27+ (%)", ("panel_a_row", 3, "rate_pct"), 6.6, 1),
    Check("F3S", "OR starszy o 1", ("or_controls", 0, "or"), 0.67, 2),
    Check("F3S", "OR starszy o 2+", ("or_controls", 1, "or"), 0.41, 2),
    Check("F3S", "OR młodszy o 1", ("or_controls", 2, "or"), 0.92, 2),
    # spec: "65% profili"; cache has the swipe share (65,6%), no profile share
    Check("F3S", "udział swipe'ów do 18–20 (%)", ("share_swipes_to_1820_pct",), 65, 0, tol=1.0),
    Check("F5S", "AME (p.p.)", ("ame_pp", "est"), 1.9, 1),
    Check("F5S", "AME lo", ("ame_pp", "lo"), 0.7, 1),
    Check("F5S", "AME hi", ("ame_pp", "hi"), 3.1, 1),
    Check("F5S", "margines (p.p.; ze specyfikacji, nie z cache)", ("margin_pp",), 1.5, 1),
    Check("F6S", "kropki oczekiwane /1000", ("dots", "expected"), 44, 0),
    Check("F6S", "kropki obserwowane /1000", ("dots", "observed"), 62, 0),
    Check("F6S", "udział oczekiwany (%)", ("expected_share_pct",), 4.4, 1),
    Check("F6S", "udział obserwowany (%)", ("observed_share_pct",), 6.2, 1),
    Check("F6S", "oczekiwane", ("expected",), 341.8, 1),
    Check("F6S", "obserwowane", ("observed",), 482, 0),
    Check("F6S", "stosunek", ("ratio",), 1.41, 2),
    Check("F6S", "stosunek lo", ("ratio_lo",), 1.27, 2),
    Check("F6S", "stosunek hi", ("ratio_hi",), 1.54, 2),
    Check("F7S", "udział: wiek (%)", ("share_pct", "age"), 90.6, 1),
    Check("F7S", "udział: styl życia (%)", ("share_pct", "lifestyle"), 5.5, 1),
    Check("F7S", "udział: zainteresowania (%)", ("share_pct", "interests"), 3.9, 1),
    Check("F7S", "różnica ΔLL", ("diff", "est"), -524.1, 1),
    Check("F7S", "różnica ΔLL lo", ("diff", "lo"), -905.6, 1),
    Check("F7S", "różnica ΔLL hi", ("diff", "hi"), -323.4, 1),
]


def _get(d, path):
    for k in path:
        d = d[k]
    return d


def run(figs: list[str] | None = None) -> list[dict]:
    """Return one row per check: cache value, control, status; also verifies the saved JSON."""
    rows = []
    loaded: dict[str, dict] = {}
    for c in CHECKS:
        if figs and c.fig not in figs:
            continue
        if c.fig not in loaded:
            modname, _, func = MODULES[c.fig].partition(":")
            mod = importlib.import_module(f"rentfriends.viz.{modname}")
            loaded[c.fig] = getattr(mod, func or "load")()
        data = loaded[c.fig]
        v = _get(data, c.path) * c.scale
        tol = c.tol if c.tol is not None else 0.5 * 10**-c.decimals + 1e-9
        ok = abs(v - c.control) <= tol
        stem = f"{c.fig[:-1]}_slides" if c.fig.endswith("S") else c.fig
        saved = st.FIG_DIR / "data" / f"{stem}.json"
        in_json = None
        if saved.exists():
            sd = json.loads(saved.read_text())
            try:
                in_json = abs(_get(sd, c.path) * c.scale - v) < 1e-12
            except KeyError:
                in_json = False
        rows.append(
            {
                "fig": c.fig,
                "label": c.label,
                "cache": v,
                "control": c.control,
                "match_rounded": ok,
                "json_matches_cache": in_json,
            }
        )
    return rows
