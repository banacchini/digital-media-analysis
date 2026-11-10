# ruff: noqa: E501
"""Build all figures: ``uv run --frozen python -m rentfriends.viz.build --all``.

Reads cached results only (no refits). Writes ``reports/figures/{paper,slide}/`` and ``data/F{n}.json``.
"""

from __future__ import annotations

import argparse
import importlib

from . import style as st

ORDER = [
    ("F1", "f1_ladder"),
    ("F2", "f2_sex"),
    ("F3", "f3_age"),
    ("F4", "f4_fallback"),
    ("F5", "f5_bio"),
    ("F6", "f6_reciprocity"),
]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--all", action="store_true", help="build every figure")
    ap.add_argument("figs", nargs="*", help="figure ids, e.g. F1 F3")
    ap.add_argument("--check", action="store_true", help="only write style_check.png")
    args = ap.parse_args(argv)
    st.style_check()
    if args.check:
        return 0
    wanted = {f.upper() for f in args.figs}
    if not args.all and not wanted:
        ap.error("give --all or figure ids")
    for fig_id, mod_name in ORDER:
        if not args.all and fig_id not in wanted:
            continue
        mod = importlib.import_module(f"rentfriends.viz.{mod_name}")
        for variant in st.VARIANTS:
            paths, _ = mod.build(variant)
            for p in paths:
                print(f"{fig_id} {variant}: {p.relative_to(st.REPO)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
