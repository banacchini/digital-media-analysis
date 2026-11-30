# ruff: noqa: E501
"""Warn about claim ids used in the deck that are missing from the registry or from main.tex.

    uv run --frozen python scripts/check_deck_drift.py

Warnings only (exit 0), except ids missing from the registry/claims.json, which exit 1.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
# any string literal that looks like a registry id (stream prefix + dashes), also inside id arrays
CALL = re.compile(r"\"((?:d|g|h1|h2|h3a|t2|lim)-[a-z0-9-]+)\"")


def main() -> int:
    registry = {c["id"] for c in yaml.safe_load((ROOT / "docs/preprint/claims.yaml").read_text())}
    exported = set(json.loads((ROOT / "deck/claims.json").read_text()))
    tex = (ROOT / "paper/preprint/main.tex").read_text()
    in_tex = set(re.findall(r"\\claim[vci]?\{([^}]+)\}", tex)) | set(
        re.findall(r"%\s*claim:\s*([a-z0-9-]+)", tex)
    )
    used: dict[str, list[str]] = {}
    d = ROOT / "deck"
    for p in [
        *d.glob("*.typ"),
        *d.glob("sections/*.typ"),
        *d.glob("minimal/*.typ"),
        *d.glob("minimal/sections/*.typ"),
    ]:
        for m in CALL.finditer(p.read_text()):
            used.setdefault(m.group(1), []).append(p.name)
    err = 0
    for cid, where in sorted(used.items()):
        if cid not in registry:
            print(f"ERROR: '{cid}' not in claims.yaml ({where[0]})")
            err += 1
        elif cid not in exported:
            print(f"ERROR: '{cid}' excluded from claims.json (tylko-notatka/[własne]) ({where[0]})")
            err += 1
        elif cid not in in_tex:
            print(
                f"WARNING: '{cid}' no longer in main.tex (\\claim macro or '% claim:') ({where[0]})"
            )
    print(f"{len(used)} ids used in deck; {err} error(s)")
    return 1 if err else 0


if __name__ == "__main__":
    sys.exit(main())
