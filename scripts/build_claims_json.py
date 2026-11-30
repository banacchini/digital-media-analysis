# ruff: noqa: E501
"""Generate deck/claims.json from docs/preprint/claims.yaml (same formatting as the preprint macros).

    uv run --frozen python scripts/build_claims_json.py

Rounding is done once, in scripts/extract_claims.py, and stored in the ``makro_plain*`` fields of the
registry; ``build_claims_tex.py`` and this script both only read those fields (no duplicated rules).
Per id: display (value), ci (interval), value_ci (as in the \\claim macro), status, chip, wersja_danych, zrodlo.
Entries marked ``tylko-notatka`` or "[własne]" are not exported, so they cannot reach a slide.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_claims_tex import ROOT  # noqa: E402


def chip(status: str) -> str:
    s = status.lower()
    if s.startswith("konfirm"):
        return "K"
    if s.startswith("pre-rejestrowane (8) i post hoc"):
        return "PR/PH"
    if s.startswith("pre-rej"):
        return "PR"
    if s.startswith("post hoc") or s.startswith("nie interpretowana"):
        return "PH"
    if s.startswith("eksplor"):
        return "E"
    return status


def nb(t: str) -> str:
    """Non-breaking space inside grouped numbers (116 414) so slides never split them."""
    return re.sub(r"(?<=\d) (?=\d{3}\b)", "\u00a0", t)


def excluded(c: dict) -> bool:
    return c.get("weryfikacja") == "tylko-notatka" or "[własne]" in str(c.get("zrodlo", "")).lower()


def build() -> dict:
    claims = yaml.safe_load((ROOT / "docs/preprint/claims.yaml").read_text())
    out = {}
    for c in claims:
        if excluded(c):
            continue
        out[c["id"]] = {
            "display": nb(c["makro_plain_v"]),
            "ci": nb(c["makro_plain_ci"]),
            "value_ci": nb(c["makro_plain"]),
            "status": c["status"],
            "chip": chip(c["status"]),
            "wersja_danych": c["wersja_danych"],
            "zrodlo": c["zrodlo"],
        }
    return out


def main() -> None:
    data = build()
    path = ROOT / "deck/claims.json"
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True) + "\n")
    print(f"{len(data)} claims written to {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
