# Figury F1–F6 (RentFriends, M2)

Wszystkie figury powstają z zapisanych wyników (cache i JSON); nie ma refitów ani nowego bootstrapu.

## Jak odtworzyć

```bash
uv run --frozen python -m rentfriends.viz.build --all        # wszystkie figury + style_check.png
uv run --frozen python -m rentfriends.viz.build --slides --charts  # + wykresy bez slajdu (typst/chart/); samo --slides: SVG dla Typst + podglądy PNG (wariant `paper` niezmieniany; z --paper przebuduje go)
uv run --frozen python -m rentfriends.viz.build F1 F3        # wybrane
uv run --frozen python scripts/check_figure_numbers.py       # wartości kontrolne vs cache
uv run --frozen pytest tests/test_viz_numbers.py             # liczby i brak zakazanych sformułowań
```

Wymagane lokalnie (poza gitem): `data/interim/h2/`, `data/interim/h1_notebook/<sha12>/`, `reports/h3a/*.json`, `reports/graph/numbers.json`.

## Struktura

- `paper/F{n}_*.{pdf,svg,png}`: preprint, szerokość 16 cm, PDF wektorowy (fonty TrueType), bez tytułu.
- `slide/F{n}_*.{pdf,svg,png}`: prezentacja 16:9, czcionka ≥ 14 pt, tytuł-komunikat; SVG do HTML/Typst (tekst zamieniony na krzywe).
- `typst/F{n}_s{k}.svg`: slajdy Typst, 1600×900, jasny styl redakcyjny (Lato + C059), kroki kumulatywne; `typst/_test.typ` osadza wszystko na stronach 16:9; `typst/preview/` to podglądy PNG z kompilacji Typst. Generator: `viz/slides.py`, styl: `viz/slides_style.py`.
- `typst/chart/F{n}_s{k}.svg`: **same wykresy** (bez nagłówka i stopki, przezroczyste tło, przycięty viewBox; zostają etykiety potrzebne do odczytu: jednostki, wartości, liczba-bohater). Zastrzeżenia (N, estymator, status, wersja danych, „czego to NIE znaczy”) są wtedy do wpisania na slajdzie; ich treść jest w `captions.md` i w wersji pełnej `typst/F{n}_s{k}.svg`. Podglądy: `typst/preview/chart/`.
- `data/F{n}.json`: agregaty użyte na rysunku (zero `bio`, `user_key`).
- `captions.md`: szkice podpisów; `INVENTORY.md`, `GAPS.md`, `MANIFEST.md`, `style_check.png`.

Styl: `src/rentfriends/viz/style.py` (paleta, kodowanie kolor + kształt + styl linii, osie OR w skali log, przecinek dziesiętny).

Kontrola liczb obejmuje też figury slajdowe (`F1S`–`F7S`, wartości pochodne): `scripts/check_figure_numbers.py F1S F2S F3S F5S F6S F7S`.
