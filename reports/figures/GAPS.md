# GAPS: czego brakuje i dlaczego

Stan: Faza 1. Wpisy z kosztem obliczenia (szacunek, nie pomiar).

| # | Fig. | Brak | Dlaczego | Koszt obliczenia | Skutek dla figury |
|---|---|---|---|---|---|
| 1 | F4 | efekty odbiorców z M1 w cross-fittingu; wyniki obu swipe'ów dla par | liczone w pamięci w `run_all.z8_results_c`, nie zapisane | pełny retrening M1 w 5 foldach P1 (refit, poza zakresem tego zadania) | fallback: PNG z notebooka (c), niezgodny styl, bez wspólnego CI |
| 2 | F4 | poprawność mapowania indeksów w analizie (c) | `_uid_A/_uid_B` (kody nadawców) mapowane przez słownik kluczowany kodami odbiorców; `hierarchy.py`, `reciprocity.py` | poprawka kodu + powtórzenie Z8 (retrening M1) | PNG fallback prawdopodobnie odzwierciedla błąd; wymaga decyzji zespołu |
| 3 | F4 | wartości krzywych | `numbers.json.results_c` ma tylko liczności wierszy | – | brak CI Wilsona, brak liczności par w koszykach |
| 4 | F6 | dane 5 koszyków szansy | `bin_df` rysowane w `z7_results_b`, nie zapisywane | powtórzenie Z7 z OOF M1 (retrening) | tylko dwa słupki z liczb, bez PNG |
| 5 | F6 | kalibracja p̂ w uniwersum par; wrażliwość na 246 par z jednym swipe'em | nie policzone w strumieniu grafu | niskie, jeśli OOF zapisane (nie są) | zaznaczone w podpisie |
| 6 | F1 | CI dla logLoss; P2 dla M0, M2, M3; zmienność ziaren | nie policzone | bootstrap po nadawcach z OOF (OOF nie na dysku) | podpis: brak CI i brak P2; `numbers.json` ma P2 tylko dla M1 |
| 7 | F2 | CI różnicy luk w p.p. (11,5 vs 9,7) | nie policzone w H2 | bootstrap po nadawcach z danych wierszowych (nowa estymacja) | tylko luki punktowe w adnotacji, bez CI |
| 8 | F3a | interakcja różnicy pasm z pasmem nadawcy; młodsi odbiorcy | sufit 18–20 | – | adnotacja „brak młodszych odbiorców" |
| 9 | F5 | (rozwiązane po merge #12) `audit_results.json` i `h3a.audit_plots` są w repo | – | – | rysuję z `audit_results.json` i `results.json` |
| 10 | F5b | definicje S2b, S3, S4, S5, S6 | nie ma w repo (są w notatce jako brak) | – | etykiety jako „S2b" itd., bez opisu w legendzie |
| 11 | F5 | M3 dla S7 | nie zbiega (quasi-separacja) | – | panel b tylko M2 |
| 12 | F5 | spójność etykiety M1 | `results.json` i `h3a_numbers.json`: `verdict.lme4 = "nie uruchomiony"`, `label_M1 = "brak oszacowania"`, a `audit_results.json` → `z1_trace.M1_lme4` mówi „potwierdzony" | – | M1 biorę z `audit_results.json`; rozbieżność do zgłoszenia |
| 13 | F1, F4, F6 | niezgodny hasz grafu (`1f0bb5b1…`) | nie pasuje do v0 ani v1 | – | podpisy F1, F4, F6 z adnotacją o niezweryfikowanej wersji danych |
| 14 | F3 (slajd) | udział **profili** 18–20 (prompt: 65%) | cache ma tylko swipe'y (`z2_matrix`): 65,6% swipe'ów trafia do odbiorców 18–20; udział unikalnych profili wymaga danych wierszowych | niskie (agregat po `user_key`, poza trybem read-only) | slajd mówi „65,6% → 66% swipe'ów”, nie „profili” |
| 15 | F5 (slajd) | pasmo pomijalności ±1,5 p.p. | w cache jest tylko margines w skali OR (0,905–1,105); wersja w p.p. jest wartością ze specyfikacji | niskie (przeliczenie wymaga stawki bazowej próby M2) | slajd oznacza to w stopce „wg specyfikacji, nie z cache” |
| 16 | F7 | definicje bloków ΔLL | udziały (90,6 / 5,5 / 3,9%) zgadzają się z definicją `mean`, różnica −524,1 z definicją `first` w `blocks_vi.csv`; sens definicji nie jest opisany obok plików; wersja danych (v0/v1) niezweryfikowana | – | stopka wymienia obie definicje; wariant `paper` pominięty na prośbę |
| 17 | F1–F7 (slajdy) | wariant `paper` F7 i lifting `paper` | pominięte na prośbę użytkownika w tej sesji | – | `paper/` bez zmian |
| 18 | F5c | korekta wielokrotności i CI interakcji w p.p. dla warstw płci | nie policzone w H3a (Z3 eksploracyjne) | – | panel c bez korekty; p interakcji (0,020) pochodzi z S8; status S8 w rejestrze to „default agenta” |

## Rozbieżności cache vs wartości kontrolne
Kontrola liczb (`scripts/check_figure_numbers.py`, 70 porównań F1–F3, F5, F6): wszystkie wartości kontrolne zgodne z cache po zaokrągleniu. Rozbieżności inne niż liczbowe:

0. Slajdy Typst (F1S–F7S, 37 sprawdzeń): wszystkie zgodne; jedyna rozbieżność semantyczna to udział 65,6% swipe'ów zamiast 65% profili (GAPS #14).
1. F3: `age_res.cells` (cache H1) sumuje się do N = 93 717, a nie do 92 754 jak w opisie próby H1; stawki z H1 i H2 identyczne (0,0 p.p. różnicy).
2. F4: prompt zakłada „brak CI" w istniejącym PNG; PNG ma pasmo 95% z node bootstrapu (brak natomiast liczności koszyków i przedziałów Wilsona).
3. F5: `verdict.lme4 = "nie uruchomiony"` w `results.json` i `h3a_numbers.json` kontra `audit_results.json` (patrz #12).
4. Hasz grafu (#13) i możliwy błąd mapowania indeksów w analizie (c) (#2) nie zmieniają liczb na figurach F1 i F6, ale wpływają na interpretację F4.
