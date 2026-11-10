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

## Rozbieżności cache vs wartości kontrolne
Do Fazy 3 (kontrola liczb). Dotychczas: różnice tylko w zaokrągleniach (np. F2 F→F 20,05 vs „20,0").
