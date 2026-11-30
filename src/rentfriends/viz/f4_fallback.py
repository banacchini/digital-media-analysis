# ruff: noqa: E501
"""F4 fallback: the existing notebook PNG is copied unchanged (no refit possible, see GAPS.md #1, #2)."""

from __future__ import annotations

import shutil

from . import style as st

FIG_ID = "F4"
NAME = "F4_league_FALLBACK"
SOURCE = "reports/graph/fig_league_reciprocate.png"


def build(variant: st.Variant | None = None, write: bool = True):
    """Copy the PNG once (paper only; no slide variant for a fallback)."""
    if variant == "slide":
        return [], {}
    dst_dir = st.FIG_DIR / "paper"
    dst_dir.mkdir(parents=True, exist_ok=True)
    dst = dst_dir / f"{NAME}.png"
    shutil.copyfile(st.REPO / SOURCE, dst)
    data = {
        "figure": FIG_ID,
        "mode": "fallback: istniejący PNG z notebooka (c), bez zmian",
        "numbers": "brak (wartości krzywej nie leżą na dysku)",
        "known_issue": "mapowanie D(u): kody nadawców przez słownik kodów odbiorców (GAPS #2)",
        "data_version": "v0",
        "status": "eksploracyjne, opisowe",
        "source": SOURCE,
    }
    if write:
        st.write_data(FIG_ID, data)
    return [dst], data
