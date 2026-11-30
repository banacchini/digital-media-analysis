# MANIFEST

| ID | Pliki | Źródło | Status | Uwagi |
|---|---|---|---|---|
| F1 | `paper/F1_model_ladder.*`, `slide/F1_model_ladder.*` | `reports/graph/numbers.json` | gotowe | dane v0 (hasz grafu niezweryfikowany); bez CI i bez P2 |
| F2 | `paper/F2_sex_pair.*`, `slide/F2_sex_pair.*` | cache H2 `z1_matrix` | gotowe | dane v1; luki bez CI (GAPS #7) |
| F3 | `paper/F3_age_direction.*`, `slide/F3_age_direction.*` | cache H2 `z2_matrix`, `z2_bridge` | gotowe | dane v1; N = 93 717 w obu panelach |
| F4 | `paper/F4_league_FALLBACK.png` | `reports/graph/fig_league_reciprocate.png` | fallback PNG | wejścia nie leżą na dysku; możliwy błąd mapowania indeksów (GAPS #1–#3); brak wersji `slide` |
| F5 | `paper/F5_bio_carefulness.*`, `slide/F5_bio_carefulness.*` | `reports/h3a/audit_results.json`, `results.json` | gotowe | dane v1; S2b, S3, S5, S6 bez opisów (GAPS #10); panel c: OR wg płci nadawcy (M2), eksploracyjny |
| F6 | `paper/F6_reciprocity_vs_propensity.*`, `slide/F6_reciprocity_vs_propensity.*` | `reports/graph/numbers.json` | gotowe (dwa słupki) | dane v0; bez wersji z koszykami (GAPS #4), bez PNG z notebooka |
| F1–F3, F5, F6 (slajdy Typst) | `typst/F{n}_s{k}.svg`, `typst/preview/*.png`, `data/F{n}_slides.json` | te same cache i JSON co wyżej | gotowe | 3 kroki każda; dane pochodne w JSON i w kontroli liczb |
| F7 (slajd Typst) | `typst/F7_s{1,2}.svg`, `data/F7_slides.json` | `reports/h1/rebase/blocks_vi.csv` | gotowe (tylko slajd) | wariant `paper` pominięty na prośbę; GAPS #16 |
| F4 POC (slajd Typst) | `typst/F4_poc.svg` | `reports/graph/fig_league_reciprocate.png` | gotowe, robocze | tylko slajd, czerwony znacznik, bez liczb z krzywej |
