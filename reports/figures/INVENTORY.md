# Inwentarz źródeł figur F1–F6

Stan: Faza 1, przed akceptacją. Tylko agregaty. Nic nie przeliczono; odczyt cache i JSON.

## 0. Wersja danych (SHA-256, Faza 0)

| Plik | SHA-256 rzeczywisty | Kontrakt |
|---|---|---|
| `data/processed/h1_analysis_dataset.parquet` (v0) | `7d15f84b…bf8b4` | zgodny z `docs/data-contract-v1.md` |
| `data/processed/h1_analysis_dataset_v1.parquet` (v1) | `fdbc9d3e…71463` | zgodny z `docs/data-contract-v1.md` |

- `graph/data.py:27` czyta `h1_analysis_dataset.parquet` (ścieżka v0). `graph/data.py:31` weryfikuje `H1_SHA256 = 1f0bb5b1…d3f771`, a `docs/graph/data-contract.md:7` podaje ten sam hasz.
- Ten hasz nie pasuje ani do v0, ani do v1. `verify_h1_sha256()` rzuciłoby dziś `RuntimeError`. Graf był liczony na wersji pliku, której nie mamy.
- Decyzja zespołu (czat, po raporcie Fazy 1): **cały graf (F1, F4, F6) = v0**, H1–H3a (F2, F3, F5) = v1. Zgodne z kodem grafu. Hasz `1f0bb5b1…` pozostaje niezweryfikowany, więc podpis grafu: „Dane: v0 (hasz zamrożenia grafu nie zgadza się z plikiem v0)".
- Cache H1 leży w `data/interim/h1_notebook/fdbc9d3ec8b8/` (prefiks = v1).

## 1. Tabela zbiorcza

| Fig. | Źródło | Status | Uwagi |
|---|---|---|---|
| F1 | `reports/graph/numbers.json` (`results_a`, `funnel`) | wystarcza | punkty bez CI, jak w specyfikacji; wartości kontrolne zgodne |
| F2 | `data/interim/h2/z1_matrix-*.pkl` | wystarcza | CI bootstrap po nadawcach w cache; brak CI różnicy luk w p.p. |
| F3a | `data/interim/h2/z2_matrix-*.pkl`; `h1_notebook/.../age_res.pkl` | wystarcza | CI po nadawcach są w cache H2 (`ci_low`, `ci_high`) |
| F3b | `data/interim/h2/z2_bridge-*.pkl` (krok 4) | wystarcza | wartości kontrolne zgodne |
| F5a | `reports/h3a/results.json` (`main_table`, `lme4`, `a5`) | wystarcza | M1 lme4 w `lme4`, nie w `main_table` (tam „brak oszacowania") |
| F5b | `reports/h3a/results.json` (`sensitivity_table`), `reports/h3a/audit_results.json` (`z5`) | częściowo | S2b–S6 bez definicji w repo; S7 tylko M2 |
| F4 | brak wejść na dysku | **brak** | fallback na PNG, plus problem z indeksami (sekcja F4) |
| F6 | `reports/graph/numbers.json` (`results_b`) | częściowo | dwa słupki i CI; 5 koszyków nie leży na dysku |

## 2. Szczegóły

### F1: drabina modeli
- Plik: `reports/graph/numbers.json`, klucze `results_a.{model_names, logloss_p1, auc_p1, lift_at_20_p1, baseline_logloss}`, `funnel`.
- Wartości: naiwny 0,5101, M0 0,4987, M1 0,3160, M2 0,2801, M3 0,2765 (M4 0,3160 ≡ M1, pomijany). Różnice zgodne z wartościami kontrolnymi.
- N = 92 754 (lejek). CI: brak. P2: w `numbers.json` jest `M1_P2` (logLoss 0,5083, AUC 0,6245), dla M0, M2, M3 nie ma. Dla drabiny P2 faktycznie brak.
- Figura ze specyfikacji do narysowania: tak.

### F2: para płci
- `z1_matrix-7e112571390927f6.pkl`: DataFrame 9 wierszy, kolumny `sender_sex, receiver_sex, n, k, rate, ci_low, ci_high, wilson_low, wilson_high`. `ci_low/high` = bootstrap po nadawcach, `wilson_*` = Wilson (nie klastrowany).
- Wartości: F→F 20,05 [17,37; 22,96], F→M 8,52 [6,16; 11,12], M→F 29,60 [24,82; 34,45], M→M 19,93 [16,24; 24,01]. Zgodne z kontrolnymi po zaokrągleniu do 0,1 (F→F 20,046 → 20,0).
- Wiersze z płcią O (n od 21 do 958) są w cache; poza wykresem, w podpisie. O→O ma n = 21, k = 9 (≥ 5, ale poza wykresem).
- Brak: CI różnicy luk (11,5 vs 9,7 p.p.). Luki w adnotacji policzę jako różnicę punktów (algebra, nie estymacja); CI luk do `GAPS.md`.

### F3: kierunek wieku
- Panel a: `z2_matrix-bc796820cd84ad85.pkl` (`sender_band, receiver_band, n_senders, n, k, rate, ci_low, ci_high, suppressed`). Wiersze nadawcy 18–20: 20,51 [17,86; 23,40], 13,74 [11,18; 16,38], 9,48 [7,31; 11,65], 6,57 [4,17; 9,67]. Zgodne z kontrolnymi. N = 39 616 / 11 070 / 4 630 / 3 137; liczba nadawców w komórkach 892 / 809 / 677 / 581.
- Zgodność stawek H1 i H2: `age_res.pkl` (`cells`) daje te same 20,51 / 13,74 / 9,48 / 6,57, więc różnica < 0,1 p.p.: brak. `age_res` nie ma CI dla tych komórek, więc CI bierzemy z cache H2.
- Panel b: `z2_bridge-b27cf37f6ca851f7.pkl`, krok „4. + kontrole: para płci, miasto", N = 93 717: starszy o 1 0,665 [0,595; 0,744], starszy o 2+ 0,409 [0,332; 0,504], młodszy o 1 0,922 [0,818; 1,040]. Kontrolne 0,67 / 0,41 / 0,92 zgodne po zaokrągleniu. Estymator: pooled logit, SE klastrowane dwustronnie.
- Próby: **`age_res.cells` sumuje się do N = 93 717 (nie 92 754)**, czyli analiza wieku w notebooku H1 leży na próbie H2/H3a; N = 92 754 (próba H1) występuje tylko w kroku 1 mostu H1→H2. Podpis podaje 93 717 dla obu paneli i wspomina 92 754 przy OR bez kontroli.
- Kontrolne OR bez kontroli (0,62) jest w kroku 1–3, tylko do tekstu.

### F5: staranność bio
- `reports/h3a/results.json` (550 kB, 2026-11-10 04:33): `main_table` (M2, M3 z OR i CI; M1 = „brak oszacowania"), `lme4` (współczynniki i SE, `has_bio_wald`, `lrt_p`), `a5` (AME w p.p.), `sensitivity_table` (spec × model).
- M2 1,130 (1,044–1,222), M3 1,189 (1,070–1,320), AME 1,90 (0,70–3,11): zgodne. M1 lme4 1,132 (1,028–1,247) z bloku `lme4`/`h3a_numbers.json`.
- Panel b, M2: S1 1,138; S2a 1,064 (0,972–1,165); S2b 1,127; S3 1,128; S4 1,130; S5 1,135; S6 1,130; S7 1,123. Kontrola aktywności, wiek+aktywność, słownik tagów v1: `data/interim/h3a/cache/Z5_*__M2.json` i `lme4__Z5_*.json`.
- **Rozbieżność:** `reports/h3a/export/h3a_numbers.json` ma `verdict.lme4 = "nie uruchomiony"` i `label_M1 = "brak oszacowania"`, a ten sam plik zawiera blok `M1_lme4`. `results.json` ma to samo w `verdict`. Wartości lme4 biorę z bloku `lme4`.
- Po merge `main` (#12, `efc7d5f`) w repo są `reports/h3a/audit_results.json` (`z1_trace` z M1 lme4, M2, M3 i etykietami; `z2_table`, `z3_by_sender_sex`, `z4`, `z5` z 12 wierszami) oraz `h3a/audit_plots.py` (`scenario_table`, `plot_scenarios`) i `reports/h3a/audit/*.csv|png`. Panel a: `z1_trace`; panel b: `sensitivity_table` (S1–S7) + `z5`.
- `audit_results.json` → `z1_trace.M1_lme4` ma etykietę „potwierdzony", więc przestarzałe `verdict.lme4` w `results.json` i `h3a_numbers.json` ignoruję.
- N = 93 717; 1 538 nadawców, 1 359 odbiorców.

### F4: krzywa wzajemności (c)
- (a) Efekty odbiorców z M1 w cross-fittingu: **nie leżą na dysku** (nie ma żadnych `.npy/.npz/.pt` ani pickli grafu; w `run_all.py` `receiver_biases` są liczone w pamięci w `z8_results_c`).
- (b) Wyniki obu swipe'ów dla par: nie są zapisane jako artefakt; odtworzenie wymaga `data/processed/h1_analysis_dataset.parquet` (v0, o niezgodnym haszu).
- `numbers.json.results_c` ma tylko liczby (1 354 odbiorców, średni percentyl 50,04, liczby wierszy krzywych 10 i 10). Brak wartości krzywej.
- Wniosek: wyjątek na przeliczenie koszyków nie ma zastosowania, bo bez (a) nie da się policzyć D(u). Decyzja zespołu: **fallback** `fig_league_reciprocate.png` → `paper/F4_league_FALLBACK.png`, z ostrzeżeniem o błędzie mapowania w podpisie.
- **Błąd w kodzie analizy (c), potwierdzony w kodzie i na danych:**
  - `graph/data.py:156-160`: `sender_idx` i `receiver_idx` to osobne `pd.Categorical`, więc ten sam użytkownik ma różne kody w obu rolach (sprawdzone: 8 z 1 144 użytkowników w obu rolach ma ten sam kod, 0,7%).
  - `reciprocity.build_pair_universe` ustawia `_uid_A` i `_uid_B` jako **kody nadawców**.
  - `hierarchy.p_reciprocate_by_rank_diff` mapuje je przez `desire_map` kluczowaną **kodami odbiorców** (`desire_scores.set_index("receiver_idx")`).
  - Skutek: D(A) i D(B) w krzywej 2 dotyczą w praktyce przypadkowych odbiorców, więc płaska krzywa (~28%) może być artefaktem. To samo dla strony nadawcy w `desire_rank_diff` (krzywa 1).
  - Nie edytuję kodu (tryb read-only); wymaga decyzji zespołu. Dopóki nie zostanie naprawione, PNG z notebooka (c) nie jest wiarygodny.

### F6: wzajemność ponad propensje
- `reports/graph/numbers.json` → `results_b`: `n_pairs` 7 715, `observed_matches` 482, `expected_matches` 341,84, `ratio_obs_exp` 1,4100, `bootstrap_ci_lo` 1,2678, `bootstrap_ci_hi` 1,5438. Zgodne z kontrolnymi.
- 5 koszyków szansy: nie ma w `numbers.json` (`bin_df` jest rysowane i nie zapisywane). Wersja z koszykami: niemożliwa → dwa słupki z liczb, bez PNG.
- CI: node bootstrap; nie obejmuje niepewności p̂ (zgodnie z notatką).

## 3. Istniejące funkcje rysujące do ponownego użycia

| Moduł | Funkcje | Uwaga |
|---|---|---|
| `h2_figs` | `STYLE`, `sex_matrix`, `age_matrix`, `age_or`, `bridge`, `estimators`, `cv_deltas`, `save_all` | czytają słownik `R` z `h2_audit.run_all`, nie goły cache; ponowne użycie wymaga rekonstrukcji `R` |
| `h3a.story_figs` | `fig_a`, `fig_b`, `fig_c`, `check_fig`, `export_fig` | wejście `a5` z `results.json`; do sprawdzenia, czy pasują do specyfikacji F5 |
| `h3a.figs`, `h3a.theme` | `apply_style`, `FigureSaver`, `apply_theme` | styl H3a, do zastąpienia |
| `graph.plots` | `plot_model_ladder`, `plot_reciprocity_bars`, `plot_p_reciprocate_by_rank_diff` | pobierają DataFrame'y z `run_all`, których nie ma na dysku |
| `unified_figs` | `fig_sex_matrix`, `fig_block_increments`, … | czwarty styl; niepotrzebny |

Plan: nowe funkcje rysujące w `viz/` czytające bezpośrednio cache/JSON; istniejące funkcje tylko jako wzór.
