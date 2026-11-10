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


MODULES = {"F1": "f1_ladder"}

CHECKS: list[Check] = [
    Check("F1", "naiwny", ("values", "naive"), 0.5101, 4),
    Check("F1", "M0", ("values", "M0"), 0.4987, 4),
    Check("F1", "M1", ("values", "M1"), 0.3160, 4),
    Check("F1", "M2", ("values", "M2"), 0.2801, 4),
    Check("F1", "M3", ("values", "M3"), 0.2765, 4),
    Check("F1", "krok M0->M1", ("steps", "M0->M1"), -0.1827, 4),
    Check("F1", "krok M1->M2", ("steps", "M1->M2"), -0.0359, 4),
    Check("F1", "krok M2->M3", ("steps", "M2->M3"), -0.0036, 4),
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
            mod = importlib.import_module(f"rentfriends.viz.{MODULES[c.fig]}")
            loaded[c.fig] = mod.load()
        data = loaded[c.fig]
        v = _get(data, c.path) * c.scale
        ok = round(v, c.decimals) == round(c.control, c.decimals)
        saved = st.FIG_DIR / "data" / f"{c.fig}.json"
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
