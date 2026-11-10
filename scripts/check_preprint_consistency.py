# ruff: noqa: E501
"""Check figure captions and data versions in main.tex against reports/figures/captions.md and the registry.

uv run --frozen python scripts/check_preprint_consistency.py
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
TEX = (ROOT / "paper/preprint/main.tex").read_text()
CAP = (ROOT / "reports/figures/captions.md").read_text()

# figure -> (pdf, label, data version in captions.md, keywords that must survive in the preprint caption)
FIGS = {
    "F1": ("F1_model_ladder.pdf", "fig:f1", "v0", ["bez CI", "P2", "v0"]),
    "F6": (
        "F6_reciprocity_vs_propensity.pdf",
        "fig:f6",
        "v0",
        ["v0", "eksploracyjne", "niepewności"],
    ),
    "F2": ("F2_sex_pair.pdf", "fig:f2", "v1", ["v1", "bez przedziału", "feed"]),
    "F3": ("F3_age_direction.pdf", "fig:f3", "v1", ["v1", "post hoc", "nie podobieństwo"]),
    "F5": (
        "F5_bio_carefulness.pdf",
        "fig:f5",
        "v1",
        ["v1", "nie efekt", "nie jest decyzją o najmie"],
    ),
}


def main() -> int:
    errs = []
    for fid, (pdf, label, ver, kws) in FIGS.items():
        if pdf not in TEX or not (ROOT / "reports/figures/paper" / pdf).exists():
            errs.append(f"{fid}: pdf not included or missing")
        sec = re.search(rf"## {fid}:.*?(?=\n## |\Z)", CAP, flags=re.S)
        if not sec or f"**Dane.** {ver}" not in sec.group(0):
            errs.append(f"{fid}: data version in captions.md is not {ver}")
        m = re.search(rf"\\caption\{{(.*?)\}}\\label\{{{label}\}}", TEX, flags=re.S)
        if not m:
            errs.append(f"{fid}: caption/label {label} not found")
            continue
        for kw in kws:
            if kw not in m.group(1):
                errs.append(f"{fid}: caption lacks '{kw}'")
    claims = yaml.safe_load((ROOT / "docs/preprint/claims.yaml").read_text())
    used = set(re.findall(r"\\claim(?:v|ci)?\{([^}]*)\}", TEX))
    ids = {c["id"] for c in claims}
    for u in sorted(used - ids):
        errs.append(f"macro id not in registry: {u}")
    graph_ids = {c["id"] for c in claims if c["strumien"] == "graf" and c["wersja_danych"] == "v0"}
    print(
        f"figures checked: {len(FIGS)}; macros used: {len(used)}; graph v0 claims: {len(graph_ids)}"
    )
    for e in errs:
        print("ERR", e)
    print("OK" if not errs else f"{len(errs)} problem(s)")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
