#!/usr/bin/env bash
# Regenerate deck/claims.json, run the three deck checks, compile deck/main.pdf.
set -euo pipefail
cd "$(dirname "$0")/.."
uv run --frozen python scripts/build_claims_json.py
uv run --frozen python scripts/build_deck_assets.py
uv run --frozen python scripts/check_deck_numbers.py
uv run --frozen python scripts/check_deck_phrases.py
uv run --frozen python scripts/check_deck_drift.py
typst compile --root . deck/main.typ deck/main.pdf
typst compile --root . deck/minimal/main.typ deck/minimal/main.pdf
echo "OK: deck/main.pdf"
