# Figury F1–F6 (RentFriends, M2)

Wszystkie figury powstają z zapisanych wyników (cache i JSON); nie ma refitów ani nowego bootstrapu.

## Jak odtworzyć

```bash
uv run --frozen python -m rentfriends.viz.build --all        # wszystkie figury + style_check.png
uv run --frozen python -m rentfriends.viz.build F1 F3        # wybrane
uv run --frozen python scripts/check_figure_numbers.py       # wartości kontrolne vs cache
uv run --frozen pytest tests/test_viz_numbers.py             # liczby i brak zakazanych sformułowań
```

Wymagane lokalnie (poza gitem): `data/interim/h2/`, `data/interim/h1_notebook/<sha12>/`, `reports/h3a/*.json`, `reports/graph/numbers.json`.

## Struktura

- `paper/F{n}_*.{pdf,svg,png}`: preprint, szerokość 16 cm, PDF wektorowy (fonty TrueType), bez tytułu.
- `slide/F{n}_*.{pdf,svg,png}`: prezentacja 16:9, czcionka ≥ 14 pt, tytuł-komunikat; SVG do HTML/Typst (tekst zamieniony na krzywe).
- `data/F{n}.json`: agregaty użyte na rysunku (zero `bio`, `user_key`).
- `captions.md`: szkice podpisów; `INVENTORY.md`, `GAPS.md`, `MANIFEST.md`, `style_check.png`.

Styl: `src/rentfriends/viz/style.py` (paleta, kodowanie kolor + kształt + styl linii, osie OR w skali log, przecinek dziesiętny).
