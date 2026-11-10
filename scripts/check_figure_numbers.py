# ruff: noqa: E501
"""Compare control values with the cache and the saved figure data. Prints differences.

Usage: uv run --frozen python scripts/check_figure_numbers.py [F1 F2 ...]
Exit code 1 if any cache value differs from its control value beyond rounding.
"""

from __future__ import annotations

import sys

from rentfriends.viz import checks


def main(argv: list[str]) -> int:
    rows = checks.run(argv or None)
    bad = 0
    for r in rows:
        flag = "OK " if r["match_rounded"] else "DIFF"
        js = {True: "json=ok", False: "json=ROZBIEŻNY", None: "json=brak"}[r["json_matches_cache"]]
        print(
            f"{flag} {r['fig']} {r['label']:<14} cache={r['cache']:.6f} kontrola={r['control']} {js}"
        )
        bad += (not r["match_rounded"]) or (r["json_matches_cache"] is False)
    print(f"\n{len(rows)} sprawdzeń, {bad} problemów")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
