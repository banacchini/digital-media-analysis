"""Read-only loaders for cached results (repo-local caches only; never raw rows)."""

from __future__ import annotations

import json
import pickle
from pathlib import Path

from .style import REPO

H2_CACHE = REPO / "data" / "interim" / "h2"
H1_CACHE_ROOT = REPO / "data" / "interim" / "h1_notebook"


def _newest(files: list[Path], what: str) -> Path:
    if not files:
        raise FileNotFoundError(f"no cache file for {what}")
    return max(files, key=lambda p: p.stat().st_mtime)


def h2(step: str):
    """Newest pickle of an H2 cache step, e.g. ``z2_matrix`` (key hash differs by code version)."""
    p = _newest(list(H2_CACHE.glob(f"{step}-*.pkl")), f"h2:{step}")
    with p.open("rb") as f:
        return pickle.load(f)


def h1(name: str):
    """Pickle from the newest H1 notebook cache folder, e.g. ``age_res``."""
    dirs = [d for d in H1_CACHE_ROOT.iterdir() if d.is_dir()] if H1_CACHE_ROOT.exists() else []
    d = _newest(dirs, "h1_notebook")
    with (d / f"{name}.pkl").open("rb") as f:
        return pickle.load(f)


def h1_cache_dir_name() -> str:
    dirs = [d for d in H1_CACHE_ROOT.iterdir() if d.is_dir()]
    return _newest(dirs, "h1_notebook").name


def json_file(rel: str) -> dict:
    return json.loads((REPO / rel).read_text())
