# Rejestr twierdzeń (preprint)

Plik generowany przez `scripts/extract_claims.py` z `reports/`, `data/interim/` (cache) i notebooków. Pełna precyzja jest w `claims.yaml`. Nie edytuj ręcznie: zmień źródło lub skrypt i uruchom `uv run --frozen python scripts/extract_claims.py`.

## Reguły zaokrągleń (tekst)

- OR i ΔLL: 2 miejsca po przecinku. logLoss: 4 miejsca (dokładność źródła). κ i AUC: 3 miejsca, różnice AUC: 4.
- Odsetki i p.p.: 1 miejsce. Przecinek dziesiętny. Zaokrąglanie *half-up* na zapisie dziesiętnym wartości z cache (nie na zapisie binarnym).
- Wygrywa cache. Przykład: stawka F→F w cache to 20,046…%, czyli „20,0%” (nie 20,1%).
- CI w nawiasie: `(95% CI: dół; góra)`; dla κ w walidacji tagów jest to 90% CI (tak w źródle).

## Statystyki rejestru

- Liczba wpisów: 134; weryfikacja: notebook: 5, json: 121, cache: 4, tylko-notatka: 4

## Tabela rejestru

| id | strumień | wartość (tekst) | wersja | status | weryfikacja | do weryfikacji człowiek |
|---|---|---|---|---|---|---|
| `d-swipes-all` | dane | 116 414 | v0=v1 | eksploracyjne | notebook | nie |
| `d-swipes-profile` | dane | 95 144 | v0=v1 | eksploracyjne | json | nie |
| `d-swipes-nohyd` | dane | 94 295 | v0=v1 | eksploracyjne | json | nie |
| `d-swipes-age` | dane | 93 717 | v1 | eksploracyjne | json | nie |
| `d-swipes-h1` | dane | 92 754 | v1 | eksploracyjne | json | nie |
| `d-hyd-accounts` | dane | 45 | v1 | eksploracyjne | json | nie |
| `d-hyd-swipes` | dane | 849 | v1 | eksploracyjne | json | nie |
| `d-h1-senders` | dane | 1 525 | v1 | eksploracyjne | json | nie |
| `d-h1-receivers` | dane | 1 354 | v1 | eksploracyjne | json | nie |
| `d-age-senders` | dane | 1 538 | v1 | eksploracyjne | json | nie |
| `d-age-receivers` | dane | 1 359 | v1 | eksploracyjne | json | nie |
| `d-right-share-h1` | dane | 20,7% | v1 | eksploracyjne | json | nie |
| `d-right-share-age` | dane | 20,6% | v1 | eksploracyjne | json | nie |
| `d-sex-sample` | dane | 91 598 | v1 | eksploracyjne | json | nie |
| `d-sex-O` | dane | 2 697 | v1 | eksploracyjne | json | nie |
| `d-pairs` | dane | 7 715 | v0 | eksploracyjne | json | tak: wyjaśnić 7 715 vs 7 790 |
| `d-matches` | dane | 482 | v0 | eksploracyjne | json | tak: wyjaśnić 482 vs 487 |
| `d-v1-interests-changed` | dane | 56,6% | v1 | eksploracyjne | json | nie |
| `d-v1-lifestyle-shared-changed` | dane | 16,5% | v1 | eksploracyjne | json | nie |
| `d-v1-field-changed` | dane | 0,0% | v1 | eksploracyjne | json | nie |
| `d-asof-first-sender` | dane | 46,3% | v1 | eksploracyjne | json | nie |
| `d-bio-empty` | dane | 45,0% | v1 | eksploracyjne | json | nie |
| `d-share-1820` | dane | 65,6% | v1 | eksploracyjne | cache | tak: potwierdzić, czy wolno podać udział swipe'ów zamiast profili (G13) |
| `d-lifestyle-missing` | dane | (zdanie bez liczby) | v1 | eksploracyjne | notebook | nie: to zdanie z notebooka |
| `g-naive` | graf | 0,5101 | v0 | eksploracyjne | json | nie |
| `g-m0` | graf | 0,4987 | v0 | eksploracyjne | json | nie |
| `g-m1` | graf | 0,3160 | v0 | eksploracyjne | json | nie |
| `g-m2` | graf | 0,2801 | v0 | eksploracyjne | json | nie |
| `g-m3` | graf | 0,2765 | v0 | eksploracyjne | json | nie |
| `g-step-naive-m0` | graf | −0,0114 | v0 | eksploracyjne | json | nie |
| `g-step-m0-m1` | graf | −0,1827 | v0 | eksploracyjne | json | nie |
| `g-step-m1-m2` | graf | −0,0359 | v0 | eksploracyjne | json | nie |
| `g-step-m2-m3` | graf | −0,0036 | v0 | eksploracyjne | json | nie |
| `g-step-m1-m3` | graf | −0,0395 | v0 | eksploracyjne | json | nie |
| `g-auc-m1-p1` | graf | 0,903 | v0 | eksploracyjne | json | nie |
| `g-auc-m1-p2` | graf | 0,624 | v0 | eksploracyjne | json | tak: potwierdzić, że M1_P2 oznacza zimny start po nadawcy (definicja protokołu nie jest w pliku) |
| `g-m4-withdrawn` | graf | (zdanie bez liczby) | v0 | eksploracyjne | json | nie |
| `g-obs-matches` | graf | 482 | v0 | eksploracyjne | json | nie |
| `g-exp-matches` | graf | 341,8 | v0 | eksploracyjne | json | nie |
| `g-ratio` | graf | 1,41 (95% CI: 1,27; 1,54) | v0 | eksploracyjne | json | nie |
| `g-obs-share` | graf | 6,2% | v0 | eksploracyjne | json | nie |
| `g-exp-share` | graf | 4,4% | v0 | eksploracyjne | json | nie |
| `g-calib-threshold` | graf | 18,7% | v0 | eksploracyjne | json | nie |
| `g-single-swipe` | graf | 246 | v0 | eksploracyjne | notebook | nie |
| `g-b-explanations` | graf | (zdanie bez liczby) | v0 | eksploracyjne | tylko-notatka | nie: brak liczby, ale potwierdzić brzmienie |
| `g-c-withdrawn` | graf | (zdanie bez liczby) | v0 | eksploracyjne | tylko-notatka | tak: potwierdzić, że błąd mapowania został stwierdzony (GAPS #2) |
| `h2-rate-FF` | H2 | 20,0% (95% CI: 17,4; 23,0) | v1 | eksploracyjne | json | nie |
| `h2-rate-FM` | H2 | 8,5% (95% CI: 6,2; 11,1) | v1 | eksploracyjne | json | nie |
| `h2-rate-MF` | H2 | 29,6% (95% CI: 24,8; 34,5) | v1 | eksploracyjne | json | nie |
| `h2-rate-MM` | H2 | 19,9% (95% CI: 16,2; 24,0) | v1 | eksploracyjne | json | nie |
| `h2-gap-F` | H2 | 11,5 p.p. | v1 | eksploracyjne | json | nie |
| `h2-gap-M` | H2 | 9,7 p.p. | v1 | eksploracyjne | json | nie |
| `h2-gap-diff` | H2 | 1,9 p.p. | v1 | eksploracyjne | json | tak: notatka H2 oznacza rachunek różnicy luk jako [własne]; tu liczone z F2.json, ale CI brak |
| `h2-age-rate-0` | H2 | 20,5% (95% CI: 17,9; 23,4) | v1 | post hoc | json | nie |
| `h2-age-rate-1` | H2 | 13,7% (95% CI: 11,2; 16,4) | v1 | post hoc | json | nie |
| `h2-age-rate-2` | H2 | 9,5% (95% CI: 7,3; 11,6) | v1 | post hoc | json | nie |
| `h2-age-rate-3` | H2 | 6,6% (95% CI: 4,2; 9,7) | v1 | post hoc | json | nie |
| `h2-or-older-by-1` | H2 | 0,67 (95% CI: 0,59; 0,74) | v1 | post hoc | json | tak: interpretacja kierunku (kara za starszego odbiorcę) pochodzi z notatek |
| `h2-or-older-by-2plus` | H2 | 0,41 (95% CI: 0,33; 0,50) | v1 | post hoc | json | tak: interpretacja kierunku (kara za starszego odbiorcę) pochodzi z notatek |
| `h2-or-younger-by-1` | H2 | 0,92 (95% CI: 0,82; 1,04) | v1 | post hoc | json | tak: interpretacja kierunku (kara za starszego odbiorcę) pochodzi z notatek |
| `h2-or-bridge-older1-h1sample` | H2 | 0,62 (95% CI: 0,56; 0,68) | v1 | post hoc | cache | nie |
| `h2-or-bridge-older2-h1sample` | H2 | 0,356 (95% CI: 0,293; 0,431) | v1 | post hoc | cache | nie |
| `h2-or-bridge-older2-h2sample` | H2 | 0,354 (95% CI: 0,292; 0,430) | v1 | post hoc | cache | nie |
| `h2-glmm-scale` | H2 | (zdanie bez liczby) | v1 | post hoc | notebook | tak: uzasadnienie wyboru pooled po zobaczeniu wyników (D18 vs pooled) |
| `h2-var-sender` | H2 | 7,43 | v1 | pre-rejestrowane | json | nie |
| `h2-var-receiver` | H2 | 0,56 | v1 | pre-rejestrowane | json | nie |
| `h1-crit-diff` | H1 | −524,10 (95% CI: −905,62; −323,40) | v1 | konfirmacyjne | json | nie |
| `h1-diff-interests` | H1 | 7,34 (95% CI: −81,40; 83,00) | v1 | konfirmacyjne | json | nie |
| `h1-share-age` | H1 | 90,6% (95% CI: 70,8; 96,0) | v1 | post hoc | json | nie |
| `h1-share-ls-int` | H1 | 9,4% (95% CI: 4,0; 29,2) | v1 | post hoc | json | nie |
| `h1-share-int` | H1 | 3,9% (95% CI: 0,6; 19,2) | v1 | post hoc | json | nie |
| `h1-share-ls` | H1 | 5,5% (95% CI: 1,4; 17,3) | v1 | post hoc | json | nie |
| `h1-ratio-v1` | H1 | 1,41 (95% CI: 0,18; 13,18) | v1 | post hoc | json | nie |
| `h1-ratio-v0` | H1 | 3,05 (95% CI: 0,27; 26,03) | v0 | post hoc | json | nie |
| `h1-auc-gain-last` | H1 | +0,0007 (95% CI: −0,0015; +0,0030) | v1 | konfirmacyjne | json | nie |
| `h1-auc-gain-first` | H1 | +0,0099 (95% CI: +0,0036; +0,0164) | v1 | konfirmacyjne | json | nie |
| `h1-auc-controls` | H1 | 0,616 | v1 | eksploracyjne | json | nie |
| `h1-auc-full` | H1 | 0,643 | v1 | eksploracyjne | json | nie |
| `h1-dll-age` | H1 | 533,77 (95% CI: 341,78; 915,39) | v1 | post hoc | json | nie |
| `h1-dll-lifestyle` | H1 | 32,59 (95% CI: 8,87; 118,38) | v1 | post hoc | json | nie |
| `h1-dll-interests` | H1 | 23,09 (95% CI: 4,09; 116,68) | v1 | post hoc | json | nie |
| `h1-sens12` | H1 | 12 | v1 | pre-rejestrowane (8) i post hoc (4) | json | nie |
| `h1-shuffle-obs` | H1 | 30,33 | v1 | konfirmacyjne | json | nie |
| `h1-shuffle-null` | H1 | 5,07 (95% CI: 0,38; 14,73) | v1 | konfirmacyjne | json | nie |
| `h1-dictionary-dependence` | H1 | (zdanie bez liczby) | v1 | post hoc | json | tak: decyzje o tagach (cooking, scalenia) podjął jeden recenzent |
| `h1-or-older-by-1` | H1 | 0,62 (95% CI: 0,57; 0,68) | v1 | post hoc | json | nie |
| `h1-or-older-by-2plus` | H1 | 0,35 (95% CI: 0,29; 0,43) | v1 | post hoc | json | nie |
| `h1-or-younger-by-1` | H1 | 0,97 (95% CI: 0,87; 1,09) | v1 | post hoc | json | nie |
| `t2-a-n` | T2 | 128 | v0→v1 | post hoc | json | nie |
| `t2-a-agree` | T2 | 96,1% | v0→v1 | post hoc | json | nie |
| `t2-a-kappa` | T2 | 0,960 (90% CI: 0,928; 0,984) | v0→v1 | post hoc | json | tak: nie w pełni ślepy jedyny recenzent |
| `t2-a-weighted` | T2 | 99,97% | v0→v1 | post hoc | json | nie |
| `t2-b-n` | T2 | 68 | v0→v1 | post hoc | json | nie |
| `t2-b-agree` | T2 | 86,8% | v0→v1 | post hoc | json | nie |
| `t2-b-kappa` | T2 | 0,756 (90% CI: 0,632; 0,868) | v0→v1 | post hoc | json | tak: granica hobby/styl życia słabo zgodna |
| `t2-b-weighted` | T2 | 92,3% | v0→v1 | post hoc | json | nie |
| `t2-threshold` | T2 | 95% | v0→v1 | post hoc | json | nie |
| `t2-reviewer` | T2 | (zdanie bez liczby) | v0→v1 | post hoc | json | tak: kto był recenzentem i jak ślepa była ocena |
| `h3a-m1` | H3a | 1,13 (95% CI: 1,03; 1,25) | v1 | pre-rejestrowane | json | tak: lme4 jest warunkowy względem nadawcy i daje 1,13 (jak M2) |
| `h3a-m2` | H3a | 1,13 (95% CI: 1,04; 1,22) | v1 | pre-rejestrowane | json | nie |
| `h3a-m3` | H3a | 1,19 (95% CI: 1,07; 1,32) | v1 | pre-rejestrowane | json | tak: różnica M2 vs M3 (1,13 vs 1,19) nie ma przetestowanego wyjaśnienia |
| `h3a-ame` | H3a | 1,9 p.p. (95% CI: 0,7; 3,1) | v1 | pre-rejestrowane | json | nie |
| `h3a-margin-lo` | H3a | 0,905 | v1 | pre-rejestrowane | json | nie |
| `h3a-margin-hi` | H3a | 1,105 | v1 | pre-rejestrowane | json | nie |
| `h3a-margin-log` | H3a | 0,1 | v1 | pre-rejestrowane | json | nie |
| `h3a-m2-hi90` | H3a | 1,207 | v1 | pre-rejestrowane | json | tak: brzmienie etykiety końcowej (D-H3a-33) |
| `h3a-m2-p` | H3a | 0,0024 | v1 | pre-rejestrowane | json | nie |
| `h3a-mde` | H3a | 1,12 | v1 | pre-rejestrowane | json | nie |
| `h3a-s2a` | H3a | 1,06 (95% CI: 0,97; 1,16) | v1 | pre-rejestrowane | json | tak: interpretacja S2a |
| `h3a-activity-m2` | H3a | 1,10 (95% CI: 1,02; 1,18) | v1 | post hoc | json | tak: interpretacja kontroli aktywności |
| `h3a-activity-lme4` | H3a | 1,09 (95% CI: 0,99; 1,21) | v1 | post hoc | json | tak: jeden z najsilniejszych punktów do obrony |
| `h3a-age-activity-lme4` | H3a | 1,11 (95% CI: 1,00; 1,22) | v1 | post hoc | json | nie |
| `h3a-m4-eligible` | H3a | 17 | v1 | pre-rejestrowane | json | tak: największa luka identyfikacyjna |
| `h3a-m4-threshold` | H3a | 30 | v1 | pre-rejestrowane | json | nie |
| `h3a-m4-receivers` | H3a | 1 359 | v1 | pre-rejestrowane | json | nie |
| `h3a-m5` | H3a | 1,03 (95% CI: 1,00; 1,06) | v1 | pre-rejestrowane | json | nie |
| `h3a-m6` | H3a | 0,0034 (95% CI: 0,0019; 0,0050) | v1 | pre-rejestrowane | json | nie |
| `h3a-m6-base` | H3a | 0,633 | v1 | pre-rejestrowane | json | nie |
| `h3a-sanity-ok` | H3a | 12 | v1 | pre-rejestrowane | json | tak: zarzut o walidację SE |
| `h3a-sanity-se-short` | H3a | 13,8% | v1 | pre-rejestrowane | json | tak |
| `h3a-sanity-reps` | H3a | 20 | v1 | pre-rejestrowane | json | nie |
| `h3a-labels-rule` | H3a | (zdanie bez liczby) | v1 | pre-rejestrowane | json | tak: brzmienie etykiety końcowej (D-H3a-33) |
| `h3a-s8-or-F` | H3a | 1,26 (95% CI: 1,13; 1,40) | v1 | pre-rejestrowane (wrażliwość S8: prompt h3a-notebook-prompt.md, commit 5298c51, 2026-11-02; wyniki: commit e72f738, 2026-11-03) | json | tak: interpretacja różnicy między płciami jest eksploracyjna |
| `h3a-s8-or-M` | H3a | 1,03 (95% CI: 0,94; 1,13) | v1 | pre-rejestrowane (wrażliwość S8: prompt h3a-notebook-prompt.md, commit 5298c51, 2026-11-02; wyniki: commit e72f738, 2026-11-03) | json | tak: interpretacja różnicy między płciami jest eksploracyjna |
| `h3a-s8-interaction-coef` | H3a | −0,18 | v1 | pre-rejestrowane (wrażliwość S8: prompt h3a-notebook-prompt.md, commit 5298c51, 2026-11-02; wyniki: commit e72f738, 2026-11-03) | json | tak: interakcja na skali logitowej; nie sprawdzono skali addytywnej |
| `h3a-s8-interaction-p` | H3a | 0,020 | v1 | pre-rejestrowane (wrażliwość S8: prompt h3a-notebook-prompt.md, commit 5298c51, 2026-11-02; wyniki: commit e72f738, 2026-11-03) | json | tak |
| `h3a-s8-interaction-chi2` | H3a | 7,82 | v1 | pre-rejestrowane (wrażliwość S8: prompt h3a-notebook-prompt.md, commit 5298c51, 2026-11-02; wyniki: commit e72f738, 2026-11-03) | json | nie |
| `h3a-s8-O-senders` | H3a | 28 | v1 | nie interpretowana (post hoc audyt Z3) | json | nie |
| `h3a-s8-O-swipes` | H3a | 855 | v1 | nie interpretowana (post hoc audyt Z3) | json | nie |
| `h3a-s8-sentence` | H3a | (zdanie bez liczby) | v1 | pre-rejestrowane (wrażliwość S8: prompt h3a-notebook-prompt.md, commit 5298c51, 2026-11-02; wyniki: commit e72f738, 2026-11-03) | json | tak: eksploracyjne |
| `lim-g1` | dane | (zdanie bez liczby) | v1 | eksploracyjne | notebook | nie |
| `lim-right-swipe` | dane | (zdanie bez liczby) | v1 | eksploracyjne | tylko-notatka | nie |
| `lim-one-reviewer` | dane | (zdanie bez liczby) | v1 | eksploracyjne | tylko-notatka | tak |
| `lim-data-version` | dane | (zdanie bez liczby) | v0/v1 | eksploracyjne | json | tak: SHA parquetu grafu (1f0bb5b1…) nie pasuje do v0 ani v1 |

## Mapa makro → treść (co edytuje zespół)

W LaTeX: `\claim{id}` (wartość z CI), `\claimv{id}` (sama wartość), `\claimci{id}` (sam przedział). Treść makra zmienia się tylko przez rejestr (`claims.yaml`) i `scripts/build_claims_tex.py`.

| makro | wartość (`\claimv`) | pełne (`\claim`) | przedział (`\claimci`) |
|---|---|---|---|
| `\claim{d-swipes-all}` | 116 414 | 116 414 |  |
| `\claim{d-swipes-profile}` | 95 144 | 95 144 |  |
| `\claim{d-swipes-nohyd}` | 94 295 | 94 295 |  |
| `\claim{d-swipes-age}` | 93 717 | 93 717 |  |
| `\claim{d-swipes-h1}` | 92 754 | 92 754 |  |
| `\claim{d-hyd-accounts}` | 45 | 45 |  |
| `\claim{d-hyd-swipes}` | 849 | 849 |  |
| `\claim{d-h1-senders}` | 1 525 | 1 525 |  |
| `\claim{d-h1-receivers}` | 1 354 | 1 354 |  |
| `\claim{d-age-senders}` | 1 538 | 1 538 |  |
| `\claim{d-age-receivers}` | 1 359 | 1 359 |  |
| `\claim{d-right-share-h1}` | 20,7% | 20,7% |  |
| `\claim{d-right-share-age}` | 20,6% | 20,6% |  |
| `\claim{d-sex-sample}` | 91 598 | 91 598 |  |
| `\claim{d-sex-O}` | 2 697 | 2 697 |  |
| `\claim{d-pairs}` | 7 715 | 7 715 |  |
| `\claim{d-matches}` | 482 | 482 |  |
| `\claim{d-v1-interests-changed}` | 56,6% | 56,6% |  |
| `\claim{d-v1-lifestyle-shared-changed}` | 16,5% | 16,5% |  |
| `\claim{d-v1-field-changed}` | 0,0% | 0,0% |  |
| `\claim{d-asof-first-sender}` | 46,3% | 46,3% |  |
| `\claim{d-bio-empty}` | 45,0% | 45,0% |  |
| `\claim{d-share-1820}` | 65,6% | 65,6% |  |
| `\claim{g-naive}` | 0,5101 | 0,5101 |  |
| `\claim{g-m0}` | 0,4987 | 0,4987 |  |
| `\claim{g-m1}` | 0,3160 | 0,3160 |  |
| `\claim{g-m2}` | 0,2801 | 0,2801 |  |
| `\claim{g-m3}` | 0,2765 | 0,2765 |  |
| `\claim{g-step-naive-m0}` | −0,0114 | −0,0114 |  |
| `\claim{g-step-m0-m1}` | −0,1827 | −0,1827 |  |
| `\claim{g-step-m1-m2}` | −0,0359 | −0,0359 |  |
| `\claim{g-step-m2-m3}` | −0,0036 | −0,0036 |  |
| `\claim{g-step-m1-m3}` | −0,0395 | −0,0395 |  |
| `\claim{g-auc-m1-p1}` | 0,903 | 0,903 |  |
| `\claim{g-auc-m1-p2}` | 0,624 | 0,624 |  |
| `\claim{g-obs-matches}` | 482 | 482 |  |
| `\claim{g-exp-matches}` | 341,8 | 341,8 |  |
| `\claim{g-ratio}` | 1,41 | 1,41 (95% CI: 1,27; 1,54) | 1,27; 1,54 |
| `\claim{g-obs-share}` | 6,2% | 6,2% |  |
| `\claim{g-exp-share}` | 4,4% | 4,4% |  |
| `\claim{g-calib-threshold}` | 18,7% | 18,7% |  |
| `\claim{g-single-swipe}` | 246 | 246 |  |
| `\claim{h2-rate-FF}` | 20,0% | 20,0% (95% CI: 17,4; 23,0) | 17,4; 23,0 |
| `\claim{h2-rate-FM}` | 8,5% | 8,5% (95% CI: 6,2; 11,1) | 6,2; 11,1 |
| `\claim{h2-rate-MF}` | 29,6% | 29,6% (95% CI: 24,8; 34,5) | 24,8; 34,5 |
| `\claim{h2-rate-MM}` | 19,9% | 19,9% (95% CI: 16,2; 24,0) | 16,2; 24,0 |
| `\claim{h2-gap-F}` | 11,5 p.p. | 11,5 p.p. |  |
| `\claim{h2-gap-M}` | 9,7 p.p. | 9,7 p.p. |  |
| `\claim{h2-gap-diff}` | 1,9 p.p. | 1,9 p.p. |  |
| `\claim{h2-age-rate-0}` | 20,5% | 20,5% (95% CI: 17,9; 23,4) | 17,9; 23,4 |
| `\claim{h2-age-rate-1}` | 13,7% | 13,7% (95% CI: 11,2; 16,4) | 11,2; 16,4 |
| `\claim{h2-age-rate-2}` | 9,5% | 9,5% (95% CI: 7,3; 11,6) | 7,3; 11,6 |
| `\claim{h2-age-rate-3}` | 6,6% | 6,6% (95% CI: 4,2; 9,7) | 4,2; 9,7 |
| `\claim{h2-or-older-by-1}` | 0,67 | 0,67 (95% CI: 0,59; 0,74) | 0,59; 0,74 |
| `\claim{h2-or-older-by-2plus}` | 0,41 | 0,41 (95% CI: 0,33; 0,50) | 0,33; 0,50 |
| `\claim{h2-or-younger-by-1}` | 0,92 | 0,92 (95% CI: 0,82; 1,04) | 0,82; 1,04 |
| `\claim{h2-or-bridge-older1-h1sample}` | 0,62 | 0,62 (95% CI: 0,56; 0,68) | 0,56; 0,68 |
| `\claim{h2-or-bridge-older2-h1sample}` | 0,356 | 0,356 (95% CI: 0,293; 0,431) | 0,293; 0,431 |
| `\claim{h2-or-bridge-older2-h2sample}` | 0,354 | 0,354 (95% CI: 0,292; 0,430) | 0,292; 0,430 |
| `\claim{h2-var-sender}` | 7,43 | 7,43 |  |
| `\claim{h2-var-receiver}` | 0,56 | 0,56 |  |
| `\claim{h1-crit-diff}` | −524,10 | −524,10 (95% CI: −905,62; −323,40) | −905,62; −323,40 |
| `\claim{h1-diff-interests}` | 7,34 | 7,34 (95% CI: −81,40; 83,00) | −81,40; 83,00 |
| `\claim{h1-share-age}` | 90,6% | 90,6% (95% CI: 70,8; 96,0) | 70,8; 96,0 |
| `\claim{h1-share-ls-int}` | 9,4% | 9,4% (95% CI: 4,0; 29,2) | 4,0; 29,2 |
| `\claim{h1-share-int}` | 3,9% | 3,9% (95% CI: 0,6; 19,2) | 0,6; 19,2 |
| `\claim{h1-share-ls}` | 5,5% | 5,5% (95% CI: 1,4; 17,3) | 1,4; 17,3 |
| `\claim{h1-ratio-v1}` | 1,41 | 1,41 (95% CI: 0,18; 13,18) | 0,18; 13,18 |
| `\claim{h1-ratio-v0}` | 3,05 | 3,05 (95% CI: 0,27; 26,03) | 0,27; 26,03 |
| `\claim{h1-auc-gain-last}` | +0,0007 | +0,0007 (95% CI: −0,0015; +0,0030) | −0,0015; +0,0030 |
| `\claim{h1-auc-gain-first}` | +0,0099 | +0,0099 (95% CI: +0,0036; +0,0164) | +0,0036; +0,0164 |
| `\claim{h1-auc-controls}` | 0,616 | 0,616 |  |
| `\claim{h1-auc-full}` | 0,643 | 0,643 |  |
| `\claim{h1-dll-age}` | 533,77 | 533,77 (95% CI: 341,78; 915,39) | 341,78; 915,39 |
| `\claim{h1-dll-lifestyle}` | 32,59 | 32,59 (95% CI: 8,87; 118,38) | 8,87; 118,38 |
| `\claim{h1-dll-interests}` | 23,09 | 23,09 (95% CI: 4,09; 116,68) | 4,09; 116,68 |
| `\claim{h1-sens12}` | 12 | 12 |  |
| `\claim{h1-shuffle-obs}` | 30,33 | 30,33 |  |
| `\claim{h1-shuffle-null}` | 5,07 | 5,07 (95% CI: 0,38; 14,73) | 0,38; 14,73 |
| `\claim{h1-or-older-by-1}` | 0,62 | 0,62 (95% CI: 0,57; 0,68) | 0,57; 0,68 |
| `\claim{h1-or-older-by-2plus}` | 0,35 | 0,35 (95% CI: 0,29; 0,43) | 0,29; 0,43 |
| `\claim{h1-or-younger-by-1}` | 0,97 | 0,97 (95% CI: 0,87; 1,09) | 0,87; 1,09 |
| `\claim{t2-a-n}` | 128 | 128 |  |
| `\claim{t2-a-agree}` | 96,1% | 96,1% |  |
| `\claim{t2-a-kappa}` | 0,960 | 0,960 (90% CI: 0,928; 0,984) | 0,928; 0,984 |
| `\claim{t2-a-weighted}` | 99,97% | 99,97% |  |
| `\claim{t2-b-n}` | 68 | 68 |  |
| `\claim{t2-b-agree}` | 86,8% | 86,8% |  |
| `\claim{t2-b-kappa}` | 0,756 | 0,756 (90% CI: 0,632; 0,868) | 0,632; 0,868 |
| `\claim{t2-b-weighted}` | 92,3% | 92,3% |  |
| `\claim{t2-threshold}` | 95% | 95% |  |
| `\claim{h3a-m1}` | 1,13 | 1,13 (95% CI: 1,03; 1,25) | 1,03; 1,25 |
| `\claim{h3a-m2}` | 1,13 | 1,13 (95% CI: 1,04; 1,22) | 1,04; 1,22 |
| `\claim{h3a-m3}` | 1,19 | 1,19 (95% CI: 1,07; 1,32) | 1,07; 1,32 |
| `\claim{h3a-ame}` | 1,9 p.p. | 1,9 p.p. (95% CI: 0,7; 3,1) | 0,7; 3,1 |
| `\claim{h3a-margin-lo}` | 0,905 | 0,905 |  |
| `\claim{h3a-margin-hi}` | 1,105 | 1,105 |  |
| `\claim{h3a-margin-log}` | 0,1 | 0,1 |  |
| `\claim{h3a-m2-hi90}` | 1,207 | 1,207 |  |
| `\claim{h3a-m2-p}` | 0,0024 | 0,0024 |  |
| `\claim{h3a-mde}` | 1,12 | 1,12 |  |
| `\claim{h3a-s2a}` | 1,06 | 1,06 (95% CI: 0,97; 1,16) | 0,97; 1,16 |
| `\claim{h3a-activity-m2}` | 1,10 | 1,10 (95% CI: 1,02; 1,18) | 1,02; 1,18 |
| `\claim{h3a-activity-lme4}` | 1,09 | 1,09 (95% CI: 0,99; 1,21) | 0,99; 1,21 |
| `\claim{h3a-age-activity-lme4}` | 1,11 | 1,11 (95% CI: 1,00; 1,22) | 1,00; 1,22 |
| `\claim{h3a-m4-eligible}` | 17 | 17 |  |
| `\claim{h3a-m4-threshold}` | 30 | 30 |  |
| `\claim{h3a-m4-receivers}` | 1 359 | 1 359 |  |
| `\claim{h3a-m5}` | 1,03 | 1,03 (95% CI: 1,00; 1,06) | 1,00; 1,06 |
| `\claim{h3a-m6}` | 0,0034 | 0,0034 (95% CI: 0,0019; 0,0050) | 0,0019; 0,0050 |
| `\claim{h3a-m6-base}` | 0,633 | 0,633 |  |
| `\claim{h3a-sanity-ok}` | 12 | 12 |  |
| `\claim{h3a-sanity-se-short}` | 13,8% | 13,8% |  |
| `\claim{h3a-sanity-reps}` | 20 | 20 |  |
| `\claim{h3a-s8-or-F}` | 1,26 | 1,26 (95% CI: 1,13; 1,40) | 1,13; 1,40 |
| `\claim{h3a-s8-or-M}` | 1,03 | 1,03 (95% CI: 0,94; 1,13) | 0,94; 1,13 |
| `\claim{h3a-s8-interaction-coef}` | −0,18 | −0,18 |  |
| `\claim{h3a-s8-interaction-p}` | 0,020 | 0,020 |  |
| `\claim{h3a-s8-interaction-chi2}` | 7,82 | 7,82 |  |
| `\claim{h3a-s8-O-senders}` | 28 | 28 |  |
| `\claim{h3a-s8-O-swipes}` | 855 | 855 |  |

## Pozycje wykluczone z tekstu (widoczne tylko w notatkach lub `[własne]`)

Nie wprowadzam ich do szkicu bez jawnej zgody zespołu.

- 65% wyświetlanych *profili* z pasma 18–20 (G13, karta/notatki). Zastąpione wartością z cache dla *swipe'ów* (`d-share-1820`).
- Zgodność ważona zadania B bez tagu `cooking` = 95,6% oraz 95,1% przy traktowaniu `unclear` jako wstrzymania się (`decisions.md`, notatka H1).
- OR dla F→M 0,42 i M→F 1,65 w H1 (notatka H1, H1-04); zależność ΔLL wieku od `sex_pair` (731 → 406, v0).
- Różnica luk w p.p. **z CI**; wartość 1,8 p.p. z notatki (11,5 vs 9,7) pochodzi z `[własne]`. W rejestrze jest tylko punktowa różnica z F2.json (1,9 p.p. z niezaokrąglonych luk).
- Hipoteza o niedoszacowaniu wieku przez błąd klasyfikacji pasma (`[własne]`, H2).
- Nachylenie logitu stawek 18–20 (≈ 0,4–0,5 na pasmo) i `exp(2h)` ≈ 1,97 z FE nadawcy (`[własne]`, H2).
- Liczby GLMM dla H2 (π 3,91, h 1,39, OR na pasmo 0,49) i CV H2 (AUC 0,59/0,63): są w notebooku H2 i cache, ale nie weszły do rejestru ze względu na budżet stron; do dodania na życzenie.
- Z3 (płeć nadawcy w H3a), Z8 (jakość bio), A1–A5, 12 scenariuszy H1 (zakresy ΔLL): poza rejestrem (dodatek).
- Liczba epok (100 zamiast 300), siatka hiperparametrów, MPS: tylko podpis F1 i notatka grafu. W tekście: „skrócony trening”, bez liczb.
- 74–81% braków w polach stylu życia jest w tekście notebooka H3a (`d-lifestyle-missing`, bez wartości liczbowej w makrze).
- Wynik walidacji w P2 dla M0, M2, M3: brak w pliku (tylko M1).


## Szczegóły wpisów

### `d-swipes-all` (dane)

- **Treść dozwolona:** W bazie zapisano 116 414 swipe'ów (profile i ogłoszenia).
- **Wartość / CI:** 116414
- **Estymator, skala:** —; —
- **Próba N, dane:** 116414; v0=v1
- **Status:** eksploracyjne; **weryfikacja:** notebook
- **Źródło:** notebooks/h1-hypothesis-rendered.md (lejek, §2; wartość 116414); notebooks/h2_demographics.md
- **Figura/tabela:** T1
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** —
- **Do weryfikacji przez człowieka:** nie

### `d-swipes-profile` (dane)

- **Treść dozwolona:** Swipe'y na profile (bez ogłoszeń): 95 144.
- **Wartość / CI:** 95144
- **Estymator, skala:** —; —
- **Próba N, dane:** 95144; v0=v1
- **Status:** eksploracyjne; **weryfikacja:** json
- **Źródło:** reports/h3a/results.json :: flow[0].swipes
- **Figura/tabela:** T1
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** —
- **Do weryfikacji przez człowieka:** nie

### `d-swipes-nohyd` (dane)

- **Treść dozwolona:** Po wykluczeniu kont z Hyderabadu: 94 295.
- **Wartość / CI:** 94295
- **Estymator, skala:** —; —
- **Próba N, dane:** 94295; v0=v1
- **Status:** eksploracyjne; **weryfikacja:** json
- **Źródło:** reports/h3a/results.json :: flow[1].swipes
- **Figura/tabela:** T1
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** —
- **Do weryfikacji przez człowieka:** nie

### `d-swipes-age` (dane)

- **Treść dozwolona:** Ze znanym wiekiem obu stron (próba H2 i H3a): 93 717.
- **Wartość / CI:** 93717
- **Estymator, skala:** —; —
- **Próba N, dane:** 93717; v1
- **Status:** eksploracyjne; **weryfikacja:** json
- **Źródło:** reports/h3a/results.json :: flow[2].swipes; reports/h3a/audit_results.json :: n_main
- **Figura/tabela:** T1
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** —
- **Do weryfikacji przez człowieka:** nie

### `d-swipes-h1` (dane)

- **Treść dozwolona:** Z co najmniej jednym wspólnie znanym polem stylu życia (próba H1): 92 754.
- **Wartość / CI:** 92754
- **Estymator, skala:** —; —
- **Próba N, dane:** 92754; v1
- **Status:** eksploracyjne; **weryfikacja:** json
- **Źródło:** reports/h1/v1_diff_vs_v0.json :: n_rows.h1_sample; reports/graph/numbers.json :: funnel.after_complete_case
- **Figura/tabela:** T1
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** Ta sama liczba w v0 i v1 (v1 zmienia tylko kolumny pochodne od tagów).
- **Do weryfikacji przez człowieka:** nie

### `d-hyd-accounts` (dane)

- **Treść dozwolona:** Wykluczono 45 kont z Hyderabadu.
- **Wartość / CI:** 45
- **Estymator, skala:** —; —
- **Próba N, dane:** None; v1
- **Status:** eksploracyjne; **weryfikacja:** json
- **Źródło:** reports/h3a/results.json :: hyderabad.accounts
- **Figura/tabela:** T1
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** —
- **Do weryfikacji przez człowieka:** nie

### `d-hyd-swipes` (dane)

- **Treść dozwolona:** Wykluczenie usuwa 849 swipe'ów na profile.
- **Wartość / CI:** 849
- **Estymator, skala:** —; —
- **Próba N, dane:** None; v1
- **Status:** eksploracyjne; **weryfikacja:** json
- **Źródło:** reports/h3a/results.json :: hyderabad.profile_swipes_removed
- **Figura/tabela:** T1
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** —
- **Do weryfikacji przez człowieka:** nie

### `d-h1-senders` (dane)

- **Treść dozwolona:** W próbie H1: 1 525 nadawców.
- **Wartość / CI:** 1525
- **Estymator, skala:** —; —
- **Próba N, dane:** 92754; v1
- **Status:** eksploracyjne; **weryfikacja:** json
- **Źródło:** reports/graph/numbers.json :: funnel.n_senders
- **Figura/tabela:** T1
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** —
- **Do weryfikacji przez człowieka:** nie

### `d-h1-receivers` (dane)

- **Treść dozwolona:** W próbie H1: 1 354 odbiorców.
- **Wartość / CI:** 1354
- **Estymator, skala:** —; —
- **Próba N, dane:** 92754; v1
- **Status:** eksploracyjne; **weryfikacja:** json
- **Źródło:** reports/graph/numbers.json :: funnel.n_receivers
- **Figura/tabela:** T1
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** —
- **Do weryfikacji przez człowieka:** nie

### `d-age-senders` (dane)

- **Treść dozwolona:** W próbie ze znanym wiekiem: 1 538 nadawców.
- **Wartość / CI:** 1538
- **Estymator, skala:** —; —
- **Próba N, dane:** 93717; v1
- **Status:** eksploracyjne; **weryfikacja:** json
- **Źródło:** reports/h3a/results.json :: flow[2].nadawcy
- **Figura/tabela:** T1
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** —
- **Do weryfikacji przez człowieka:** nie

### `d-age-receivers` (dane)

- **Treść dozwolona:** W próbie ze znanym wiekiem: 1 359 odbiorców.
- **Wartość / CI:** 1359
- **Estymator, skala:** —; —
- **Próba N, dane:** 93717; v1
- **Status:** eksploracyjne; **weryfikacja:** json
- **Źródło:** reports/h3a/results.json :: flow[2].odbiorcy
- **Figura/tabela:** T1
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** —
- **Do weryfikacji przez człowieka:** nie

### `d-right-share-h1` (dane)

- **Treść dozwolona:** W próbie H1 prawych swipe'ów jest 20,7%.
- **Wartość / CI:** 20.708540871552707
- **Estymator, skala:** —; —
- **Próba N, dane:** 92754; v1
- **Status:** eksploracyjne; **weryfikacja:** json
- **Źródło:** reports/h1/rebase/v0_v1_reported_numbers.csv :: E1 / odsetek prawych
- **Figura/tabela:** T1
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** —
- **Do weryfikacji przez człowieka:** nie

### `d-right-share-age` (dane)

- **Treść dozwolona:** W próbie ze znanym wiekiem prawych swipe'ów jest 20,6%.
- **Wartość / CI:** 20.62059178164047
- **Estymator, skala:** —; —
- **Próba N, dane:** 93717; v1
- **Status:** eksploracyjne; **weryfikacja:** json
- **Źródło:** reports/figures/data/F3.json :: panel_a.base_rate_pct
- **Figura/tabela:** T1
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** —
- **Do weryfikacji przez człowieka:** nie

### `d-sex-sample` (dane)

- **Treść dozwolona:** Macierz par płci opiera się na 91 598 swipe'ach z płcią F lub M po obu stronach.
- **Wartość / CI:** 91598
- **Estymator, skala:** —; —
- **Próba N, dane:** 91598; v1
- **Status:** eksploracyjne; **weryfikacja:** json
- **Źródło:** reports/figures/data/F2.json :: n_swipes_FM
- **Figura/tabela:** F2, T1
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** —
- **Do weryfikacji przez człowieka:** nie

### `d-sex-O` (dane)

- **Treść dozwolona:** Płeć O (2 697 swipe'ów po którejkolwiek stronie) jest poza modelami: komórki za małe do wnioskowania.
- **Wartość / CI:** 2697
- **Estymator, skala:** —; —
- **Próba N, dane:** None; v1
- **Status:** eksploracyjne; **weryfikacja:** json
- **Źródło:** reports/figures/data/F2.json :: n_swipes_O_excluded
- **Figura/tabela:** F2
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** —
- **Do weryfikacji przez człowieka:** nie

### `d-pairs` (dane)

- **Treść dozwolona:** Par z zapisanymi swipe'ami obu stron jest 7 715.
- **Wartość / CI:** 7715
- **Estymator, skala:** —; —
- **Próba N, dane:** None; v0
- **Status:** eksploracyjne; **weryfikacja:** json
- **Źródło:** reports/graph/numbers.json :: funnel.n_pairs_both
- **Figura/tabela:** T1, F6
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** Karta M1 podaje 7 790 par; patrz DISCREPANCIES D-05. Wersja danych grafu (v0) niezweryfikowana.
- **Do weryfikacji przez człowieka:** tak: wyjaśnić 7 715 vs 7 790

### `d-matches` (dane)

- **Treść dozwolona:** Wśród nich zrekonstruowano 482 matche (obustronny prawy swipe).
- **Wartość / CI:** 482
- **Estymator, skala:** —; —
- **Próba N, dane:** None; v0
- **Status:** eksploracyjne; **weryfikacja:** json
- **Źródło:** reports/graph/numbers.json :: funnel.n_matches_reconstructed
- **Figura/tabela:** T1, F6
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** Karta M1 podaje 487; patrz DISCREPANCIES D-05.
- **Do weryfikacji przez człowieka:** tak: wyjaśnić 482 vs 487

### `d-v1-interests-changed` (dane)

- **Treść dozwolona:** Przejście z v0 na v1 zmienia zbiór zainteresowań w 56,6% swipe'ów próby H1.
- **Wartość / CI:** 56.593785712745536
- **Estymator, skala:** —; —
- **Próba N, dane:** 92754; v1
- **Status:** eksploracyjne; **weryfikacja:** json
- **Źródło:** reports/h1/v1_diff_vs_v0.json :: share_changed_h1_sample.interests_set
- **Figura/tabela:** T1
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** —
- **Do weryfikacji przez człowieka:** nie

### `d-v1-lifestyle-shared-changed` (dane)

- **Treść dozwolona:** Zmienia liczbę wspólnych tagów stylu życia w 16,5% swipe'ów.
- **Wartość / CI:** 16.507104814886688
- **Estymator, skala:** —; —
- **Próba N, dane:** 92754; v1
- **Status:** eksploracyjne; **weryfikacja:** json
- **Źródło:** reports/h1/v1_diff_vs_v0.json :: share_changed_h1_sample.lifestyle_shared_tags_n
- **Figura/tabela:** —
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** —
- **Do weryfikacji przez człowieka:** nie

### `d-v1-field-changed` (dane)

- **Treść dozwolona:** Nie zmienia statusu zgodności żadnego z 7 pól stylu życia (0,0%).
- **Wartość / CI:** 0.0
- **Estymator, skala:** —; —
- **Próba N, dane:** 92754; v1
- **Status:** eksploracyjne; **weryfikacja:** json
- **Źródło:** reports/h1/v1_diff_vs_v0.json :: share_changed_h1_sample.lifestyle_field
- **Figura/tabela:** —
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** —
- **Do weryfikacji przez człowieka:** nie

### `d-asof-first-sender` (dane)

- **Treść dozwolona:** Dla 46,3% swipe'ów na profile cechy nadawcy pochodzą z pierwszej wersji profilu (reguła as-of, D7).
- **Wartość / CI:** 46.33608004708652
- **Estymator, skala:** —; —
- **Próba N, dane:** 95144; v1
- **Status:** eksploracyjne; **weryfikacja:** json
- **Źródło:** reports/h3a/results.json :: asof_source_counts.s.first_version / suma (arytmetyka na wartościach z pliku)
- **Figura/tabela:** —
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** Czas znany tylko w dniach; kosz first_version pokrywa się z dniem założenia konta.
- **Do weryfikacji przez człowieka:** nie

### `d-bio-empty` (dane)

- **Treść dozwolona:** Puste bio ma 45,0% ekspozycji (swipe'ów).
- **Wartość / CI:** 44.98863599987195
- **Estymator, skala:** —; —
- **Próba N, dane:** 93717; v1
- **Status:** eksploracyjne; **weryfikacja:** json
- **Źródło:** reports/h3a/results.json :: desc.share_empty_swipes
- **Figura/tabela:** —
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** —
- **Do weryfikacji przez człowieka:** nie

### `d-share-1820` (dane)

- **Treść dozwolona:** Na profile z pasma 18–20 przypada 65,6% swipe'ów; próba jest wąska i studencka.
- **Wartość / CI:** 65.59962440112253
- **Estymator, skala:** —; —
- **Próba N, dane:** 93717; v1
- **Status:** eksploracyjne; **weryfikacja:** cache
- **Źródło:** data/interim/h2/z2_matrix-*.pkl :: sum(n | receiver_band=18-20)/sum(n) (arytmetyka na cache)
- **Figura/tabela:** —
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** Notatki podają 65% wyświetlanych *profili* (G13, karta); tu liczymy udział *swipe'ów* z cache. To inna wielkość.
- **Do weryfikacji przez człowieka:** tak: potwierdzić, czy wolno podać udział swipe'ów zamiast profili (G13)

### `d-lifestyle-missing` (dane)

- **Treść dozwolona:** Pięć z siedmiu pól stylu życia ma 74–81% braków na poziomie profili (rozdzielczość pomiaru).
- **Wartość / CI:** None
- **Estymator, skala:** —; —
- **Próba N, dane:** None; v1
- **Status:** eksploracyjne; **weryfikacja:** notebook
- **Źródło:** notebooks/H3a-rendered.md (tekst: „74-81% w 5 z 7 pól”); docs/rentfriends_hipotezy_karta_eksploracji.md G14
- **Figura/tabela:** Ograniczenia
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** Liczba występuje w tekście notebooka; tekstowo wpisana w ograniczeniach jako „74–81%”.
- **Do weryfikacji przez człowieka:** nie: to zdanie z notebooka

### `g-naive` (graf)

- **Treść dozwolona:** logLoss modelu naiwnego (stała równa odsetkowi prawych): 0,5101.
- **Wartość / CI:** 0.5100693646267502
- **Estymator, skala:** P1 (transduktywny), bez CI; logLoss
- **Próba N, dane:** 92754; v0
- **Status:** eksploracyjne; **weryfikacja:** json
- **Źródło:** reports/figures/data/F1.json :: values.naive; reports/graph/numbers.json :: results_a.baseline_logloss
- **Figura/tabela:** F1
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** Wynik wstępny: brak CI, brak P2 dla drabiny, skrócony trening, wersja danych niezweryfikowana.
- **Do weryfikacji przez człowieka:** nie

### `g-m0` (graf)

- **Treść dozwolona:** M0 (cechy pary): logLoss 0,4987.
- **Wartość / CI:** 0.4986858123827481
- **Estymator, skala:** P1 (transduktywny), bez CI; logLoss
- **Próba N, dane:** 92754; v0
- **Status:** eksploracyjne; **weryfikacja:** json
- **Źródło:** reports/figures/data/F1.json :: values.M0
- **Figura/tabela:** F1
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** Wynik wstępny: brak CI, brak P2 dla drabiny, skrócony trening, wersja danych niezweryfikowana.
- **Do weryfikacji przez człowieka:** nie

### `g-m1` (graf)

- **Treść dozwolona:** M1 (M0 + propensje nadawcy i odbiorcy): logLoss 0,3160.
- **Wartość / CI:** 0.31601418878466425
- **Estymator, skala:** P1 (transduktywny), bez CI; logLoss
- **Próba N, dane:** 92754; v0
- **Status:** eksploracyjne; **weryfikacja:** json
- **Źródło:** reports/figures/data/F1.json :: values.M1
- **Figura/tabela:** F1
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** Wynik wstępny: brak CI, brak P2 dla drabiny, skrócony trening, wersja danych niezweryfikowana.
- **Do weryfikacji przez człowieka:** nie

### `g-m2` (graf)

- **Treść dozwolona:** M2 (M1 + interakcja nadawca×odbiorca): logLoss 0,2801.
- **Wartość / CI:** 0.28008668257266056
- **Estymator, skala:** P1 (transduktywny), bez CI; logLoss
- **Próba N, dane:** 92754; v0
- **Status:** eksploracyjne; **weryfikacja:** json
- **Źródło:** reports/figures/data/F1.json :: values.M2
- **Figura/tabela:** F1
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** Wynik wstępny: brak CI, brak P2 dla drabiny, skrócony trening, wersja danych niezweryfikowana.
- **Do weryfikacji przez człowieka:** nie

### `g-m3` (graf)

- **Treść dozwolona:** M3 (LightGCN): logLoss 0,2765.
- **Wartość / CI:** 0.27651816473599405
- **Estymator, skala:** P1 (transduktywny), bez CI; logLoss
- **Próba N, dane:** 92754; v0
- **Status:** eksploracyjne; **weryfikacja:** json
- **Źródło:** reports/figures/data/F1.json :: values.M3
- **Figura/tabela:** F1
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** Wynik wstępny: brak CI, brak P2 dla drabiny, skrócony trening, wersja danych niezweryfikowana.
- **Do weryfikacji przez człowieka:** nie

### `g-step-naive-m0` (graf)

- **Treść dozwolona:** Krok naiwny → M0: −0,0114.
- **Wartość / CI:** -0.011383552244002115
- **Estymator, skala:** P1 (transduktywny), bez CI; logLoss
- **Próba N, dane:** 92754; v0
- **Status:** eksploracyjne; **weryfikacja:** json
- **Źródło:** reports/figures/data/F1.json :: values.M0 − values.naive (arytmetyka)
- **Figura/tabela:** F1
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** Wynik wstępny: brak CI, brak P2 dla drabiny, skrócony trening, wersja danych niezweryfikowana.
- **Do weryfikacji przez człowieka:** nie

### `g-step-m0-m1` (graf)

- **Treść dozwolona:** Krok M0 → M1 (propensje węzłów): −0,1827.
- **Wartość / CI:** -0.18267162359808387
- **Estymator, skala:** P1 (transduktywny), bez CI; logLoss
- **Próba N, dane:** 92754; v0
- **Status:** eksploracyjne; **weryfikacja:** json
- **Źródło:** reports/figures/data/F1.json :: steps.M0->M1
- **Figura/tabela:** F1
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** Wynik wstępny: brak CI, brak P2 dla drabiny, skrócony trening, wersja danych niezweryfikowana.
- **Do weryfikacji przez człowieka:** nie

### `g-step-m1-m2` (graf)

- **Treść dozwolona:** Krok M1 → M2 (interakcja nadawca×odbiorca): −0,0359.
- **Wartość / CI:** -0.03592750621200369
- **Estymator, skala:** P1 (transduktywny), bez CI; logLoss
- **Próba N, dane:** 92754; v0
- **Status:** eksploracyjne; **weryfikacja:** json
- **Źródło:** reports/figures/data/F1.json :: steps.M1->M2
- **Figura/tabela:** F1
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** Wynik wstępny: brak CI, brak P2 dla drabiny, skrócony trening, wersja danych niezweryfikowana.
- **Do weryfikacji przez człowieka:** nie

### `g-step-m2-m3` (graf)

- **Treść dozwolona:** Krok M2 → M3 (LightGCN): −0,0036.
- **Wartość / CI:** -0.003568517836666507
- **Estymator, skala:** P1 (transduktywny), bez CI; logLoss
- **Próba N, dane:** 92754; v0
- **Status:** eksploracyjne; **weryfikacja:** json
- **Źródło:** reports/figures/data/F1.json :: steps.M2->M3
- **Figura/tabela:** F1
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** Wynik wstępny: brak CI, brak P2 dla drabiny, skrócony trening, wersja danych niezweryfikowana.
- **Do weryfikacji przez człowieka:** nie

### `g-step-m1-m3` (graf)

- **Treść dozwolona:** M3 − M1: −0,0395 (estymata punktowa, bez CI).
- **Wartość / CI:** -0.0394960240486702
- **Estymator, skala:** P1 (transduktywny), bez CI; logLoss
- **Próba N, dane:** 92754; v0
- **Status:** eksploracyjne; **weryfikacja:** json
- **Źródło:** reports/figures/data/F1.json :: values.M3 − values.M1 (arytmetyka)
- **Figura/tabela:** F1
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** Wynik wstępny: brak CI, brak P2 dla drabiny, skrócony trening, wersja danych niezweryfikowana.
- **Do weryfikacji przez człowieka:** nie

### `g-auc-m1-p1` (graf)

- **Treść dozwolona:** AUC M1 w protokole P1 wynosi 0,903; nie oznacza to trafności dla nowego użytkownika.
- **Wartość / CI:** 0.9028690634056846
- **Estymator, skala:** P1; AUC
- **Próba N, dane:** 92754; v0
- **Status:** eksploracyjne; **weryfikacja:** json
- **Źródło:** reports/graph/numbers.json :: M1_P1.auc
- **Figura/tabela:** F1
- **Zakazane sformułowania:** AUC 0,90 jako wynik nagłówkowy
- **Zastrzeżenie:** P1 zna propensję nadawcy z innych jego swipe'ów.
- **Do weryfikacji przez człowieka:** nie

### `g-auc-m1-p2` (graf)

- **Treść dozwolona:** W protokole zimnego startu (P2, tylko M1) AUC wynosi 0,624.
- **Wartość / CI:** 0.624474633724631
- **Estymator, skala:** P2 (GroupKFold po nadawcy), tylko M1; AUC
- **Próba N, dane:** 92754; v0
- **Status:** eksploracyjne; **weryfikacja:** json
- **Źródło:** reports/graph/numbers.json :: M1_P2.auc
- **Figura/tabela:** Ograniczenia
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** P2 jest w pliku tylko dla M1; drabina nie ma P2, brak CI.
- **Do weryfikacji przez człowieka:** tak: potwierdzić, że M1_P2 oznacza zimny start po nadawcy (definicja protokołu nie jest w pliku)

### `g-m4-withdrawn` (graf)

- **Treść dozwolona:** M4 (GraphSAGE) wycofano: wyniki są identyczne z M1 co do czwartego miejsca po przecinku, więc to błąd lub fallback, nie wynik.
- **Wartość / CI:** None
- **Estymator, skala:** —; —
- **Próba N, dane:** None; v0
- **Status:** eksploracyjne; **weryfikacja:** json
- **Źródło:** reports/graph/numbers.json :: results_a.logloss_p1[M1]=0.31601, [M4]=0.31600; reports/figures/data/F1.json :: excluded
- **Figura/tabela:** F1, Ograniczenia
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** Nie opisujemy GNN z cechami.
- **Do weryfikacji przez człowieka:** nie

### `g-obs-matches` (graf)

- **Treść dozwolona:** Obserwowane matche w parach z decyzją obu stron: 482.
- **Wartość / CI:** 482
- **Estymator, skala:** Σ p̂_AB·p̂_BA, p̂ z M1 w cross-fittingu; node bootstrap; liczba matchy / stosunek
- **Próba N, dane:** 7715; v0
- **Status:** eksploracyjne; **weryfikacja:** json
- **Źródło:** reports/graph/numbers.json :: results_b.observed_matches; reports/figures/data/F6.json
- **Figura/tabela:** F6
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** CI nie obejmuje niepewności p̂; kalibracja p̂ w uniwersum par nie została sprawdzona.
- **Do weryfikacji przez człowieka:** nie

### `g-exp-matches` (graf)

- **Treść dozwolona:** Oczekiwane przy niezależności decyzji, warunkowo na propensjach i cechach pary: 341,8.
- **Wartość / CI:** 341.84422071800856
- **Estymator, skala:** Σ p̂_AB·p̂_BA, p̂ z M1 w cross-fittingu; node bootstrap; liczba matchy / stosunek
- **Próba N, dane:** 7715; v0
- **Status:** eksploracyjne; **weryfikacja:** json
- **Źródło:** reports/graph/numbers.json :: results_b.expected_matches
- **Figura/tabela:** F6
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** CI nie obejmuje niepewności p̂; kalibracja p̂ w uniwersum par nie została sprawdzona.
- **Do weryfikacji przez człowieka:** nie

### `g-ratio` (graf)

- **Treść dozwolona:** Stosunek obserwowanych do oczekiwanych matchy: 1,41 (95% CI 1,27–1,54, node bootstrap).
- **Wartość / CI:** 1.4099989725952033 / [1.2677589844982364, 1.5437732927830046] (95%)
- **Estymator, skala:** Σ p̂_AB·p̂_BA, p̂ z M1 w cross-fittingu; node bootstrap; liczba matchy / stosunek
- **Próba N, dane:** 7715; v0
- **Status:** eksploracyjne; **weryfikacja:** json
- **Źródło:** reports/graph/numbers.json :: results_b.ratio_obs_exp, bootstrap_ci_lo/hi
- **Figura/tabela:** F6
- **Zakazane sformułowania:** wzajemność, dopasowanie, wspólny gust jako wniosek
- **Zastrzeżenie:** CI nie obejmuje niepewności p̂; kalibracja p̂ w uniwersum par nie została sprawdzona.
- **Do weryfikacji przez człowieka:** nie

### `g-obs-share` (graf)

- **Treść dozwolona:** Obserwowane matche to 6,2% par.
- **Wartość / CI:** 6.247569669475048
- **Estymator, skala:** Σ p̂_AB·p̂_BA, p̂ z M1 w cross-fittingu; node bootstrap; liczba matchy / stosunek
- **Próba N, dane:** 7715; v0
- **Status:** eksploracyjne; **weryfikacja:** json
- **Źródło:** reports/figures/data/F6.json :: observed_share_pct
- **Figura/tabela:** F6
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** CI nie obejmuje niepewności p̂; kalibracja p̂ w uniwersum par nie została sprawdzona.
- **Do weryfikacji przez człowieka:** nie

### `g-exp-share` (graf)

- **Treść dozwolona:** Oczekiwane to 4,4% par.
- **Wartość / CI:** 4.430903703409054
- **Estymator, skala:** Σ p̂_AB·p̂_BA, p̂ z M1 w cross-fittingu; node bootstrap; liczba matchy / stosunek
- **Próba N, dane:** 7715; v0
- **Status:** eksploracyjne; **weryfikacja:** json
- **Źródło:** reports/figures/data/F6.json :: expected_share_pct
- **Figura/tabela:** F6
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** CI nie obejmuje niepewności p̂; kalibracja p̂ w uniwersum par nie została sprawdzona.
- **Do weryfikacji przez człowieka:** nie

### `g-calib-threshold` (graf)

- **Treść dozwolona:** Nadwyżka znika, gdyby p̂ było zaniżone o ok. 18,7% w każdym kierunku.
- **Wartość / CI:** 18.743377608825142
- **Estymator, skala:** Σ p̂_AB·p̂_BA, p̂ z M1 w cross-fittingu; node bootstrap; liczba matchy / stosunek
- **Próba N, dane:** 7715; v0
- **Status:** eksploracyjne; **weryfikacja:** json
- **Źródło:** √(reports/graph/numbers.json :: results_b.ratio_obs_exp) − 1 (arytmetyka); zob. captions.md F6
- **Figura/tabela:** F6
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** CI nie obejmuje niepewności p̂; kalibracja p̂ w uniwersum par nie została sprawdzona.
- **Do weryfikacji przez człowieka:** nie

### `g-single-swipe` (graf)

- **Treść dozwolona:** 246 matchy z zapisanym jednym swipe'em jest poza próbą (G15); wrażliwość na nie nie została policzona.
- **Wartość / CI:** 246
- **Estymator, skala:** —; —
- **Próba N, dane:** 7715; v0
- **Status:** eksploracyjne; **weryfikacja:** notebook
- **Źródło:** notebooks/graph_b_reciprocity-rendered.md (tekst: „246 matchy z jednym swipe'em (wykluczone)”)
- **Figura/tabela:** Ograniczenia
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** —
- **Do weryfikacji przez człowieka:** nie

### `g-b-explanations` (graf)

- **Treść dozwolona:** Nadwyżka jest zgodna z czterema nierozróżnionymi wyjaśnieniami: wspólny gust, mechanizm feedu (G1), błędna kalibracja p̂, selekcja par.
- **Wartość / CI:** None
- **Estymator, skala:** —; —
- **Próba N, dane:** None; v0
- **Status:** eksploracyjne; **weryfikacja:** tylko-notatka
- **Źródło:** docs/aggregation/notatka_strumien_grafowy.md §4.3; reports/figures/captions.md F6
- **Figura/tabela:** F6
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** Brzmienie z notatki; nie ma liczby.
- **Do weryfikacji przez człowieka:** nie: brak liczby, ale potwierdzić brzmienie

### `g-c-withdrawn` (graf)

- **Treść dozwolona:** Analiza lig pożądania została wycofana z powodu błędu w mapowaniu indeksów i wymaga powtórzenia.
- **Wartość / CI:** None
- **Estymator, skala:** —; —
- **Próba N, dane:** None; v0
- **Status:** eksploracyjne; **weryfikacja:** tylko-notatka
- **Źródło:** reports/figures/GAPS.md pozycja #2 (F4)
- **Figura/tabela:** Wyniki (jedno zdanie)
- **Zakazane sformułowania:** silna hierarchia akceptacji, replikacja Brucha i Newmana, wnioski z krzywej
- **Zastrzeżenie:** Zero liczb i wniosków z krzywej.
- **Do weryfikacji przez człowieka:** tak: potwierdzić, że błąd mapowania został stwierdzony (GAPS #2)

### `h2-rate-FF` (H2)

- **Treść dozwolona:** Stawka prawych swipe'ów F→F: 20,0%.
- **Wartość / CI:** 20.046104482726395 / [17.36512850075374, 22.957641524656545] (95%)
- **Estymator, skala:** stawki surowe ważone swipe'ami, bootstrap po nadawcach; % prawych swipe'ów
- **Próba N, dane:** 32101; v1
- **Status:** eksploracyjne; **weryfikacja:** json
- **Źródło:** reports/figures/data/F2.json :: cells[F->F]
- **Figura/tabela:** F2
- **Zakazane sformułowania:** wolą, preferują, wolą, premia, powoduje, wygrywa, dowodzi, decyzja o najmie
- **Zastrzeżenie:** Nieskorygowane; zachowanie wśród profili pokazanych przez feed (G1).
- **Do weryfikacji przez człowieka:** nie

### `h2-rate-FM` (H2)

- **Treść dozwolona:** Stawka prawych swipe'ów F→M: 8,5%.
- **Wartość / CI:** 8.519893283841782 / [6.155697100451081, 11.124663704915301] (95%)
- **Estymator, skala:** stawki surowe ważone swipe'ami, bootstrap po nadawcach; % prawych swipe'ów
- **Próba N, dane:** 17242; v1
- **Status:** eksploracyjne; **weryfikacja:** json
- **Źródło:** reports/figures/data/F2.json :: cells[F->M]
- **Figura/tabela:** F2
- **Zakazane sformułowania:** wolą, preferują, wolą, premia, powoduje, wygrywa, dowodzi, decyzja o najmie
- **Zastrzeżenie:** Nieskorygowane; zachowanie wśród profili pokazanych przez feed (G1).
- **Do weryfikacji przez człowieka:** nie

### `h2-rate-MF` (H2)

- **Treść dozwolona:** Stawka prawych swipe'ów M→F: 29,6%.
- **Wartość / CI:** 29.601319547813493 / [24.81914767403053, 34.454373208288494] (95%)
- **Estymator, skala:** stawki surowe ważone swipe'ami, bootstrap po nadawcach; % prawych swipe'ów
- **Próba N, dane:** 24857; v1
- **Status:** eksploracyjne; **weryfikacja:** json
- **Źródło:** reports/figures/data/F2.json :: cells[M->F]
- **Figura/tabela:** F2
- **Zakazane sformułowania:** wolą, preferują, wolą, premia, powoduje, wygrywa, dowodzi, decyzja o najmie
- **Zastrzeżenie:** Nieskorygowane; zachowanie wśród profili pokazanych przez feed (G1).
- **Do weryfikacji przez człowieka:** nie

### `h2-rate-MM` (H2)

- **Treść dozwolona:** Stawka prawych swipe'ów M→M: 19,9%.
- **Wartość / CI:** 19.927577882515234 / [16.244526866276328, 24.01235714190704] (95%)
- **Estymator, skala:** stawki surowe ważone swipe'ami, bootstrap po nadawcach; % prawych swipe'ów
- **Próba N, dane:** 17398; v1
- **Status:** eksploracyjne; **weryfikacja:** json
- **Źródło:** reports/figures/data/F2.json :: cells[M->M]
- **Figura/tabela:** F2
- **Zakazane sformułowania:** wolą, preferują, wolą, premia, powoduje, wygrywa, dowodzi, decyzja o najmie
- **Zastrzeżenie:** Nieskorygowane; zachowanie wśród profili pokazanych przez feed (G1).
- **Do weryfikacji przez człowieka:** nie

### `h2-gap-F` (H2)

- **Treść dozwolona:** Luka odbiorca F − odbiorca M u nadawców F: 11,5 p.p. (różnica punktowa, bez CI).
- **Wartość / CI:** 11.526211198884614
- **Estymator, skala:** stawki surowe ważone swipe'ami, bootstrap po nadawcach; % prawych swipe'ów
- **Próba N, dane:** 91598; v1
- **Status:** eksploracyjne; **weryfikacja:** json
- **Źródło:** reports/figures/data/F2.json :: gaps_pp.F
- **Figura/tabela:** F2
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** Różnica punktowa; CI różnicy luk nie policzono (GAPS #7).
- **Do weryfikacji przez człowieka:** nie

### `h2-gap-M` (H2)

- **Treść dozwolona:** Luka odbiorca F − odbiorca M u nadawców M: 9,7 p.p. (różnica punktowa, bez CI).
- **Wartość / CI:** 9.673741665298259
- **Estymator, skala:** stawki surowe ważone swipe'ami, bootstrap po nadawcach; % prawych swipe'ów
- **Próba N, dane:** 91598; v1
- **Status:** eksploracyjne; **weryfikacja:** json
- **Źródło:** reports/figures/data/F2.json :: gaps_pp.M
- **Figura/tabela:** F2
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** Różnica punktowa; CI różnicy luk nie policzono (GAPS #7).
- **Do weryfikacji przez człowieka:** nie

### `h2-gap-diff` (H2)

- **Treść dozwolona:** Luki różnią się o 1,9 p.p.: na skali punktów procentowych niemal równoległe.
- **Wartość / CI:** 1.8524695335863548
- **Estymator, skala:** stawki surowe ważone swipe'ami, bootstrap po nadawcach; % prawych swipe'ów
- **Próba N, dane:** 91598; v1
- **Status:** eksploracyjne; **weryfikacja:** json
- **Źródło:** F2.json :: gaps_pp.F − gaps_pp.M (arytmetyka na wartościach z pliku)
- **Figura/tabela:** F2
- **Zakazane sformułowania:** premia za własną płeć
- **Zastrzeżenie:** Różnica luk bez CI; nie opisujemy jej jako efektu własnej płci nadawcy.
- **Do weryfikacji przez człowieka:** tak: notatka H2 oznacza rachunek różnicy luk jako [własne]; tu liczone z F2.json, ale CI brak

### `h2-age-rate-0` (H2)

- **Treść dozwolona:** Nadawcy 18–20, to samo pasmo (18–20): 20,5% prawych.
- **Wartość / CI:** 20.509390145395802 / [17.85603097906321, 23.402829356286688] (95%)
- **Estymator, skala:** stawki surowe, nadawcy 18–20, bootstrap po nadawcach; % prawych swipe'ów
- **Próba N, dane:** 39616; v1
- **Status:** post hoc; **weryfikacja:** json
- **Źródło:** reports/figures/data/F3.json :: panel_a.rows[diff_bands=0]
- **Figura/tabela:** F3a
- **Zakazane sformułowania:** ludzie wolą podobny wiek
- **Zastrzeżenie:** Brak młodszych odbiorców (sufit pasma 18–20); G1.
- **Do weryfikacji przez człowieka:** nie

### `h2-age-rate-1` (H2)

- **Treść dozwolona:** Nadawcy 18–20, odbiorca starszy o 1 pasmo: 13,7% prawych.
- **Wartość / CI:** 13.739837398373982 / [11.179508600939418, 16.38452757702782] (95%)
- **Estymator, skala:** stawki surowe, nadawcy 18–20, bootstrap po nadawcach; % prawych swipe'ów
- **Próba N, dane:** 11070; v1
- **Status:** post hoc; **weryfikacja:** json
- **Źródło:** reports/figures/data/F3.json :: panel_a.rows[diff_bands=1]
- **Figura/tabela:** F3a
- **Zakazane sformułowania:** ludzie wolą podobny wiek
- **Zastrzeżenie:** Brak młodszych odbiorców (sufit pasma 18–20); G1.
- **Do weryfikacji przez człowieka:** nie

### `h2-age-rate-2` (H2)

- **Treść dozwolona:** Nadawcy 18–20, starszy o 2 pasma: 9,5% prawych.
- **Wartość / CI:** 9.481641468682506 / [7.313266966038298, 11.648686795044828] (95%)
- **Estymator, skala:** stawki surowe, nadawcy 18–20, bootstrap po nadawcach; % prawych swipe'ów
- **Próba N, dane:** 4630; v1
- **Status:** post hoc; **weryfikacja:** json
- **Źródło:** reports/figures/data/F3.json :: panel_a.rows[diff_bands=2]
- **Figura/tabela:** F3a
- **Zakazane sformułowania:** ludzie wolą podobny wiek
- **Zastrzeżenie:** Brak młodszych odbiorców (sufit pasma 18–20); G1.
- **Do weryfikacji przez człowieka:** nie

### `h2-age-rate-3` (H2)

- **Treść dozwolona:** Nadawcy 18–20, starszy o 3 pasma: 6,6% prawych.
- **Wartość / CI:** 6.566783551163533 / [4.173820333152457, 9.670662130993568] (95%)
- **Estymator, skala:** stawki surowe, nadawcy 18–20, bootstrap po nadawcach; % prawych swipe'ów
- **Próba N, dane:** 3137; v1
- **Status:** post hoc; **weryfikacja:** json
- **Źródło:** reports/figures/data/F3.json :: panel_a.rows[diff_bands=3]
- **Figura/tabela:** F3a
- **Zakazane sformułowania:** ludzie wolą podobny wiek
- **Zastrzeżenie:** Brak młodszych odbiorców (sufit pasma 18–20); G1.
- **Do weryfikacji przez człowieka:** nie

### `h2-or-older-by-1` (H2)

- **Treść dozwolona:** OR prawego swipe'a, odbiorca starszy o 1 pasmo (z kontrolami): 0,67.
- **Wartość / CI:** 0.6651530791218114 / [0.5947230367890685, 0.7439237952743771] (95%)
- **Estymator, skala:** pooled logit, SE klastrowane dwustronnie (nadawca, odbiorca); kontrole: para płci, miasto; OR
- **Próba N, dane:** 93717; v1
- **Status:** post hoc; **weryfikacja:** json
- **Źródło:** reports/figures/data/F3.json :: panel_b.rows[older_by_1]
- **Figura/tabela:** F3b
- **Zakazane sformułowania:** kara za starszego jako preferencja, ludzie wolą podobny wiek
- **Zastrzeżenie:** Nie jest to niezależna replikacja H1 (te same dane, inne kontrole); G1; pasma grube.
- **Do weryfikacji przez człowieka:** tak: interpretacja kierunku (kara za starszego odbiorcę) pochodzi z notatek

### `h2-or-older-by-2plus` (H2)

- **Treść dozwolona:** OR prawego swipe'a, odbiorca starszy o 2+ pasma (z kontrolami): 0,41.
- **Wartość / CI:** 0.40909284258619705 / [0.33229060288410855, 0.5036463637631766] (95%)
- **Estymator, skala:** pooled logit, SE klastrowane dwustronnie (nadawca, odbiorca); kontrole: para płci, miasto; OR
- **Próba N, dane:** 93717; v1
- **Status:** post hoc; **weryfikacja:** json
- **Źródło:** reports/figures/data/F3.json :: panel_b.rows[older_by_2plus]
- **Figura/tabela:** F3b
- **Zakazane sformułowania:** kara za starszego jako preferencja, ludzie wolą podobny wiek
- **Zastrzeżenie:** Nie jest to niezależna replikacja H1 (te same dane, inne kontrole); G1; pasma grube.
- **Do weryfikacji przez człowieka:** tak: interpretacja kierunku (kara za starszego odbiorcę) pochodzi z notatek

### `h2-or-younger-by-1` (H2)

- **Treść dozwolona:** OR prawego swipe'a, odbiorca młodszy o 1 pasmo (z kontrolami): 0,92.
- **Wartość / CI:** 0.9222977821320818 / [0.8180012921164447, 1.0398922435988855] (95%)
- **Estymator, skala:** pooled logit, SE klastrowane dwustronnie (nadawca, odbiorca); kontrole: para płci, miasto; OR
- **Próba N, dane:** 93717; v1
- **Status:** post hoc; **weryfikacja:** json
- **Źródło:** reports/figures/data/F3.json :: panel_b.rows[younger_by_1]
- **Figura/tabela:** F3b
- **Zakazane sformułowania:** kara za starszego jako preferencja, ludzie wolą podobny wiek
- **Zastrzeżenie:** Nie jest to niezależna replikacja H1 (te same dane, inne kontrole); G1; pasma grube.
- **Do weryfikacji przez człowieka:** tak: interpretacja kierunku (kara za starszego odbiorcę) pochodzi z notatek

### `h2-or-bridge-older1-h1sample` (H2)

- **Treść dozwolona:** Bez kontroli, w próbie H1 (92 754): OR dla starszego o 1 pasmo to 0,62.
- **Wartość / CI:** 0.6201092852972542 / [0.5646486527074799, 0.681017343914717] (95%)
- **Estymator, skala:** logit, SE po nadawcy, bez kontroli; OR
- **Próba N, dane:** 92754; v1
- **Status:** post hoc; **weryfikacja:** cache
- **Źródło:** data/interim/h2/z2_bridge-*.pkl :: step 1., older_by_1
- **Figura/tabela:** F3 (tylko tekst)
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** Most H1→H2: różnicę względem 0,67 tłumaczą kontrole, nie próba ani klastrowanie.
- **Do weryfikacji przez człowieka:** nie

### `h2-or-bridge-older2-h1sample` (H2)

- **Treść dozwolona:** Most H1→H2, starszy o 2+, próba H1 (92 754): 0,356.
- **Wartość / CI:** 0.355730997965698 / [0.29328664645447633, 0.43147052361046906] (95%)
- **Estymator, skala:** logit, SE po nadawcy, bez kontroli; OR
- **Próba N, dane:** 92754; v1
- **Status:** post hoc; **weryfikacja:** cache
- **Źródło:** data/interim/h2/z2_bridge-*.pkl :: step 1., older_by_2plus
- **Figura/tabela:** DISCREPANCIES D-01
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** Rejestr rozbieżności 0,36 vs 0,35; nie używane w tekście głównym.
- **Do weryfikacji przez człowieka:** nie

### `h2-or-bridge-older2-h2sample` (H2)

- **Treść dozwolona:** Most H1→H2, starszy o 2+, próba H2 (93 717): 0,354.
- **Wartość / CI:** 0.3542265575003938 / [0.29212627162803145, 0.42952813979822657] (95%)
- **Estymator, skala:** logit, SE po nadawcy, bez kontroli; OR
- **Próba N, dane:** 93717; v1
- **Status:** post hoc; **weryfikacja:** cache
- **Źródło:** data/interim/h2/z2_bridge-*.pkl :: step 2., older_by_2plus
- **Figura/tabela:** DISCREPANCIES D-01
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** Rejestr rozbieżności 0,36 vs 0,35; nie używane w tekście głównym.
- **Do weryfikacji przez człowieka:** nie

### `h2-glmm-scale` (H2)

- **Treść dozwolona:** Model z losowymi wyrazami wolnymi nadawcy i odbiorcy (GLMM) daje OR warunkowe, dalej od 1 niż pooled; to inna wielkość, nie konkurencyjna replikacja.
- **Wartość / CI:** None
- **Estymator, skala:** GLMM (lme4) vs pooled; OR
- **Próba N, dane:** None; v1
- **Status:** post hoc; **weryfikacja:** notebook
- **Źródło:** notebooks/h2_demographics.md (tekst „Warunkowy (GLMM)”, sekcja o estymatorach)
- **Figura/tabela:** Metody
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** Wąskie CI GLMM dla efektów zależnych od nadawcy nie trafiają do wniosków.
- **Do weryfikacji przez człowieka:** tak: uzasadnienie wyboru pooled po zobaczeniu wyników (D18 vs pooled)

### `h2-var-sender` (H2)

- **Treść dozwolona:** Wariancja efektu losowego nadawcy na skali logitowej: 7,43 (lme4, H3a).
- **Wartość / CI:** 7.43259783422814
- **Estymator, skala:** GLMM, lme4; wariancja (logit)
- **Próba N, dane:** 93717; v1
- **Status:** pre-rejestrowane; **weryfikacja:** json
- **Źródło:** reports/h3a/audit_results.json :: z2_lme4_diag.var_sender
- **Figura/tabela:** Wyniki (propensje)
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** —
- **Do weryfikacji przez człowieka:** nie

### `h2-var-receiver` (H2)

- **Treść dozwolona:** Wariancja efektu losowego odbiorcy: 0,56.
- **Wartość / CI:** 0.557219409302682
- **Estymator, skala:** GLMM, lme4; wariancja (logit)
- **Próba N, dane:** 93717; v1
- **Status:** pre-rejestrowane; **weryfikacja:** json
- **Źródło:** reports/h3a/audit_results.json :: z2_lme4_diag.var_receiver
- **Figura/tabela:** Wyniki (propensje)
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** —
- **Do weryfikacji przez człowieka:** nie

### `h1-crit-diff` (H1)

- **Treść dozwolona:** Kryterium główne H1: przyrost ΔLL stylu życia minus przyrost wieku z zainteresowaniami: −524,10 (CI: −905,62; −323,40). Kryterium spełnione w kierunku przeciwnym; H1 niepotwierdzona.
- **Wartość / CI:** -524.0999552741196 / [-905.6155100049461, -323.3972925033275] (95%)
- **Estymator, skala:** pooled logit, ΔLL bloków; CI: bootstrap klastrowy (B=1000), szerszy z dwóch (nadawcy/odbiorcy); ΔLL (naiwne)
- **Próba N, dane:** 92754; v1
- **Status:** konfirmacyjne; **weryfikacja:** json
- **Źródło:** reports/h1/rebase/blocks_vi.csv :: quantity='diff: lifestyle - age+interests', definition='last'
- **Figura/tabela:** T3
- **Zakazane sformułowania:** H1 obalona, styl życia nie ma znaczenia
- **Zastrzeżenie:** ΔLL jest miarą dopasowania (zakłada niezależne swipe'y); nierówna rozdzielczość pomiaru; G1.
- **Do weryfikacji przez człowieka:** nie

### `h1-diff-interests` (H1)

- **Treść dozwolona:** Styl życia minus zainteresowania: 7,34 (CI: −81,40; 83,00); nierozstrzygnięte.
- **Wartość / CI:** 7.34015566866583 / [-81.3984839113762, 83.00002678485907] (95%)
- **Estymator, skala:** pooled logit, ΔLL bloków; CI: bootstrap klastrowy (B=1000), szerszy z dwóch (nadawcy/odbiorcy); ΔLL (naiwne)
- **Próba N, dane:** 92754; v1
- **Status:** konfirmacyjne; **weryfikacja:** json
- **Źródło:** reports/h1/rebase/blocks_vi.csv :: quantity='diff: lifestyle - interests', definition='last'
- **Figura/tabela:** T3
- **Zakazane sformułowania:** zainteresowania są najsłabsze, AUC jako blok pierwszy świadczy o przewadze stylu życia
- **Zastrzeżenie:** Zależy od klasyfikacji tagów (jeden recenzent).
- **Do weryfikacji przez człowieka:** nie

### `h1-share-age` (H1)

- **Treść dozwolona:** Wiek odpowiada za 90,6% sumy przyrostów ΔLL.
- **Wartość / CI:** 90.55470721796375 / [70.82234687876661, 95.96729302863496] (95%)
- **Estymator, skala:** pooled logit, ΔLL bloków; CI: bootstrap klastrowy (B=1000), szerszy z dwóch (nadawcy/odbiorcy); udział w sumie ΔLL (średnia po kolejnościach)
- **Próba N, dane:** 92754; v1
- **Status:** post hoc; **weryfikacja:** json
- **Źródło:** reports/h1/rebase/blocks_vi.csv :: quantity='share: age', definition='mean'
- **Figura/tabela:** T3
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** Percentylowe CI nieujemnych przyrostów jest obciążone (Q15).
- **Do weryfikacji przez człowieka:** nie

### `h1-share-ls-int` (H1)

- **Treść dozwolona:** Styl życia i zainteresowania razem: 9,4% sumy przyrostów.
- **Wartość / CI:** 9.445292782036251 / [4.032706971365041, 29.177653121233394] (95%)
- **Estymator, skala:** udział = 1 − udział wieku (udziały sumują się do 1); udział w sumie ΔLL
- **Próba N, dane:** 92754; v1
- **Status:** post hoc; **weryfikacja:** json
- **Źródło:** reports/h1/rebase/blocks_vi.csv :: 1 − share: age (arytmetyka na wartościach z pliku)
- **Figura/tabela:** T3
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** Wartość pochodna: przedział odwrócony z przedziału udziału wieku.
- **Do weryfikacji przez człowieka:** nie

### `h1-share-int` (H1)

- **Treść dozwolona:** Udział bloku: zainteresowania.
- **Wartość / CI:** 3.9171871877147093 / [0.6319527432962756, 19.225411041011924] (95%)
- **Estymator, skala:** pooled logit, ΔLL bloków; CI: bootstrap klastrowy (B=1000), szerszy z dwóch (nadawcy/odbiorcy); udział w sumie ΔLL
- **Próba N, dane:** 92754; v1
- **Status:** post hoc; **weryfikacja:** json
- **Źródło:** reports/h1/rebase/blocks_vi.csv :: quantity='share: interests', definition='mean'
- **Figura/tabela:** T3
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** —
- **Do weryfikacji przez człowieka:** nie

### `h1-share-ls` (H1)

- **Treść dozwolona:** Udział bloku: styl życia.
- **Wartość / CI:** 5.52810559432153 / [1.4388504327021632, 17.30869805397299] (95%)
- **Estymator, skala:** pooled logit, ΔLL bloków; CI: bootstrap klastrowy (B=1000), szerszy z dwóch (nadawcy/odbiorcy); udział w sumie ΔLL
- **Próba N, dane:** 92754; v1
- **Status:** post hoc; **weryfikacja:** json
- **Źródło:** reports/h1/rebase/blocks_vi.csv :: quantity='share: lifestyle', definition='mean'
- **Figura/tabela:** T3
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** —
- **Do weryfikacji przez człowieka:** nie

### `h1-ratio-v1` (H1)

- **Treść dozwolona:** Stosunek ΔLL stylu życia do zainteresowań (v1): 1,41 (CI: 0,18; 13,18), przedział obejmuje 1.
- **Wartość / CI:** 1.4112436627126395 / [0.17522664433018023, 13.17509123582419] (95%)
- **Estymator, skala:** pooled logit, ΔLL bloków; CI: bootstrap klastrowy (B=1000), szerszy z dwóch (nadawcy/odbiorcy); stosunek ΔLL
- **Próba N, dane:** 92754; v1
- **Status:** post hoc; **weryfikacja:** json
- **Źródło:** reports/h1/rebase/blocks_vi.csv :: quantity='ratio: lifestyle / interests', definition='mean'
- **Figura/tabela:** T3
- **Zakazane sformułowania:** zainteresowania są najsłabsze
- **Zastrzeżenie:** Zależy od słownika tagów; przedział obejmuje 1 w każdym z 5 wariantów.
- **Do weryfikacji przez człowieka:** nie

### `h1-ratio-v0` (H1)

- **Treść dozwolona:** Przed decyzjami walidacji tagów (v0) stosunek wynosił 3,05 (CI: 0,27; 26,03).
- **Wartość / CI:** 3.0523641573680607 / [0.26512518013539776, 26.03452443398315] (95%)
- **Estymator, skala:** pooled logit, ΔLL bloków; CI: bootstrap klastrowy (B=1000), szerszy z dwóch (nadawcy/odbiorcy); stosunek ΔLL
- **Próba N, dane:** 92754; v0
- **Status:** post hoc; **weryfikacja:** json
- **Źródło:** reports/h1/rebase/dictionary_sensitivity.csv :: scenario=i, ratio: lifestyle / interests [mean]
- **Figura/tabela:** T3
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** Wyniki zmienia klasyfikacja tagów, nie dane źródłowe.
- **Do weryfikacji przez człowieka:** nie

### `h1-auc-gain-last` (H1)

- **Treść dozwolona:** Przyrost AUC poza próbą dla stylu życia jako blok ostatni: +0,0007.
- **Wartość / CI:** 0.0006906194773788066 / [-0.0015188305836543702, 0.0029583873252034625] (95%)
- **Estymator, skala:** walidacja krzyżowa 5 foldów po nadawcach, sparowany bootstrap; ΔAUC
- **Próba N, dane:** 92754; v1
- **Status:** konfirmacyjne; **weryfikacja:** json
- **Źródło:** reports/h1/rebase/v0_v1_reported_numbers.csv :: E4/E5 / 'CV auc [last]: gain: lifestyle'
- **Figura/tabela:** T3
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** Jeden podział CV; CI warunkowe na modelach foldów. Zależność od definicji bloku (pierwszy vs ostatni).
- **Do weryfikacji przez człowieka:** nie

### `h1-auc-gain-first` (H1)

- **Treść dozwolona:** Przyrost AUC poza próbą dla stylu życia jako blok pierwszy: +0,0099.
- **Wartość / CI:** 0.009869980974940962 / [0.0036240163783312577, 0.016425069522623] (95%)
- **Estymator, skala:** walidacja krzyżowa 5 foldów po nadawcach, sparowany bootstrap; ΔAUC
- **Próba N, dane:** 92754; v1
- **Status:** konfirmacyjne; **weryfikacja:** json
- **Źródło:** reports/h1/rebase/v0_v1_reported_numbers.csv :: E4/E5 / 'CV auc [first]: gain: lifestyle'
- **Figura/tabela:** T3
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** Jeden podział CV; CI warunkowe na modelach foldów. Zależność od definicji bloku (pierwszy vs ostatni).
- **Do weryfikacji przez człowieka:** nie

### `h1-auc-controls` (H1)

- **Treść dozwolona:** AUC poza próbą, same kontrole: 0,616.
- **Wartość / CI:** 0.615956998549853
- **Estymator, skala:** CV 5 foldów po nadawcach, średnia z foldów; AUC
- **Próba N, dane:** 92754; v1
- **Status:** eksploracyjne; **weryfikacja:** json
- **Źródło:** reports/h1/rebase/v0_v1_reported_numbers.csv :: CV poziomy / AUC (średnia z 5 foldów): controls
- **Figura/tabela:** T3
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** Bez CI (średnia z foldów). Moc predykcyjna wszystkich bloków jest mała.
- **Do weryfikacji przez człowieka:** nie

### `h1-auc-full` (H1)

- **Treść dozwolona:** AUC poza próbą, model pełny: 0,643.
- **Wartość / CI:** 0.6429724612210312
- **Estymator, skala:** CV 5 foldów po nadawcach, średnia z foldów; AUC
- **Próba N, dane:** 92754; v1
- **Status:** eksploracyjne; **weryfikacja:** json
- **Źródło:** reports/h1/rebase/v0_v1_reported_numbers.csv :: CV poziomy / AUC (średnia z 5 foldów): full
- **Figura/tabela:** T3
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** Bez CI (średnia z foldów). Moc predykcyjna wszystkich bloków jest mała.
- **Do weryfikacji przez człowieka:** nie

### `h1-dll-age` (H1)

- **Treść dozwolona:** Średni przyrost ΔLL bloku wiek.
- **Wartość / CI:** 533.7715684066728 / [341.77875531237765, 915.3873669854449] (95%)
- **Estymator, skala:** pooled logit, ΔLL bloków; CI: bootstrap klastrowy (B=1000), szerszy z dwóch (nadawcy/odbiorcy); ΔLL (średnia po kolejnościach)
- **Próba N, dane:** 92754; v1
- **Status:** post hoc; **weryfikacja:** json
- **Źródło:** reports/h1/rebase/blocks_vi.csv :: quantity='dll: age', definition='mean'
- **Figura/tabela:** T3
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** CI percentylowe, obciążone (Q15).
- **Do weryfikacji przez człowieka:** nie

### `h1-dll-lifestyle` (H1)

- **Treść dozwolona:** Średni przyrost ΔLL bloku styl życia.
- **Wartość / CI:** 32.58522592642597 / [8.872381257991856, 118.3784182385082] (95%)
- **Estymator, skala:** pooled logit, ΔLL bloków; CI: bootstrap klastrowy (B=1000), szerszy z dwóch (nadawcy/odbiorcy); ΔLL (średnia po kolejnościach)
- **Próba N, dane:** 92754; v1
- **Status:** post hoc; **weryfikacja:** json
- **Źródło:** reports/h1/rebase/blocks_vi.csv :: quantity='dll: lifestyle', definition='mean'
- **Figura/tabela:** T3
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** CI percentylowe, obciążone (Q15).
- **Do weryfikacji przez człowieka:** nie

### `h1-dll-interests` (H1)

- **Treść dozwolona:** Średni przyrost ΔLL bloku zainteresowania.
- **Wartość / CI:** 23.089723473968963 / [4.085462410590482, 116.67856329594298] (95%)
- **Estymator, skala:** pooled logit, ΔLL bloków; CI: bootstrap klastrowy (B=1000), szerszy z dwóch (nadawcy/odbiorcy); ΔLL (średnia po kolejnościach)
- **Próba N, dane:** 92754; v1
- **Status:** post hoc; **weryfikacja:** json
- **Źródło:** reports/h1/rebase/blocks_vi.csv :: quantity='dll: interests', definition='mean'
- **Figura/tabela:** T3
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** CI percentylowe, obciążone (Q15).
- **Do weryfikacji przez człowieka:** nie

### `h1-sens12` (H1)

- **Treść dozwolona:** W 12 z 12 scenariuszy wrażliwości różnica przyrostów jest ujemna i jej CI nie obejmuje zera.
- **Wartość / CI:** 12
- **Estymator, skala:** pooled logit, ΔLL bloków; CI: bootstrap klastrowy (B=1000), szerszy z dwóch (nadawcy/odbiorcy); liczba scenariuszy
- **Próba N, dane:** 92754; v1
- **Status:** pre-rejestrowane (8) i post hoc (4); **weryfikacja:** json
- **Źródło:** reports/h1/rebase/sensitivity12_v1.csv :: kolumny S-WZ, S-WZ_excludes0 (zliczenie)
- **Figura/tabela:** T3
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** Brak scenariusza z Hyderabadem (O12); 8 scenariuszy pre-rejestrowanych, 4 post hoc.
- **Do weryfikacji przez człowieka:** nie

### `h1-shuffle-obs` (H1)

- **Treść dozwolona:** Obserwowany ΔLL stylu życia przewyższa ΔLL po tasowaniu odbiorców (zob. h1-shuffle-null).
- **Wartość / CI:** 30.33377319866122
- **Estymator, skala:** tasowanie całych odbiorców, 500 permutacji; ΔLL
- **Próba N, dane:** 92754; v1
- **Status:** konfirmacyjne; **weryfikacja:** json
- **Źródło:** reports/h1/rebase/v0_v1_reported_numbers.csv :: tasowanie / ΔLL stylu życia (obserwowane)
- **Figura/tabela:** T3
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** p = 1/501 to dolna granica rozdzielczości testu; brak klastrowania po nadawcach.
- **Do weryfikacji przez człowieka:** nie

### `h1-shuffle-null` (H1)

- **Treść dozwolona:** Pasmo 95% rozkładu zerowego ΔLL stylu życia.
- **Wartość / CI:** 5.073333696233792 / [0.3773208197875647, 14.729528618338723] (95%)
- **Estymator, skala:** tasowanie całych odbiorców, 500 permutacji; ΔLL
- **Próba N, dane:** 92754; v1
- **Status:** konfirmacyjne; **weryfikacja:** json
- **Źródło:** reports/h1/rebase/v0_v1_reported_numbers.csv :: tasowanie / ΔLL stylu życia (tasowanie odbiorców…)
- **Figura/tabela:** T3
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** —
- **Do weryfikacji przez człowieka:** nie

### `h1-dictionary-dependence` (H1)

- **Treść dozwolona:** Czy styl życia wnosi więcej niż zainteresowania, jest nierozstrzygnięte i zależy od słownika tagów.
- **Wartość / CI:** None
- **Estymator, skala:** —; —
- **Próba N, dane:** 92754; v1
- **Status:** post hoc; **weryfikacja:** json
- **Źródło:** reports/h1/rebase/blocks_vi.csv; reports/h1/rebase/dictionary_sensitivity.csv
- **Figura/tabela:** T3
- **Zakazane sformułowania:** zainteresowania są najsłabsze
- **Zastrzeżenie:** Jeden recenzent tagów; specyfikacja zmieniana po obejrzeniu wyników.
- **Do weryfikacji przez człowieka:** tak: decyzje o tagach (cooking, scalenia) podjął jeden recenzent

### `h1-or-older-by-1` (H1)

- **Treść dozwolona:** H1: OR dla older_by_1.
- **Wartość / CI:** 0.6209832211815705 / [0.5656472370214743, 0.6817325989597284] (95%)
- **Estymator, skala:** logit, SE klastrowane po nadawcy (cache H1 age_res); OR
- **Próba N, dane:** 93717; v1
- **Status:** post hoc; **weryfikacja:** json
- **Źródło:** reports/h1/rebase/v0_v1_reported_numbers.csv :: E6 / wiek OR: older_by_1
- **Figura/tabela:** DISCREPANCIES D-01
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** Cache age_res sumuje się do N = 93 717, nie 92 754 (zob. GAPS, DISCREPANCIES D-04). Nie w tekście głównym.
- **Do weryfikacji przez człowieka:** nie

### `h1-or-older-by-2plus` (H1)

- **Treść dozwolona:** H1: OR dla older_by_2plus.
- **Wartość / CI:** 0.3542265575003938 / [0.29212627162803145, 0.42952813979822657] (95%)
- **Estymator, skala:** logit, SE klastrowane po nadawcy (cache H1 age_res); OR
- **Próba N, dane:** 93717; v1
- **Status:** post hoc; **weryfikacja:** json
- **Źródło:** reports/h1/rebase/v0_v1_reported_numbers.csv :: E6 / wiek OR: older_by_2plus
- **Figura/tabela:** DISCREPANCIES D-01
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** Cache age_res sumuje się do N = 93 717, nie 92 754 (zob. GAPS, DISCREPANCIES D-04). Nie w tekście głównym.
- **Do weryfikacji przez człowieka:** nie

### `h1-or-younger-by-1` (H1)

- **Treść dozwolona:** H1: OR dla younger_by_1.
- **Wartość / CI:** 0.9728372004318765 / [0.8677163649173519, 1.0906930614755372] (95%)
- **Estymator, skala:** logit, SE klastrowane po nadawcy (cache H1 age_res); OR
- **Próba N, dane:** 93717; v1
- **Status:** post hoc; **weryfikacja:** json
- **Źródło:** reports/h1/rebase/v0_v1_reported_numbers.csv :: E6 / wiek OR: younger_by_1
- **Figura/tabela:** DISCREPANCIES D-01
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** Cache age_res sumuje się do N = 93 717, nie 92 754 (zob. GAPS, DISCREPANCIES D-04). Nie w tekście głównym.
- **Do weryfikacji przez człowieka:** nie

### `t2-a-n` (T2)

- **Treść dozwolona:** Zadanie A (mapowanie surowych tagów) walidowano na 128 pozycjach.
- **Wartość / CI:** 128
- **Estymator, skala:** κ Cohena; zgodność z jednym recenzentem (1 runda, reguły zamrożone); liczba pozycji
- **Próba N, dane:** 128; v0→v1
- **Status:** post hoc; **weryfikacja:** json
- **Źródło:** reports/tag-validation/A/summary.json :: n_items
- **Figura/tabela:** T2
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** —
- **Do weryfikacji przez człowieka:** nie

### `t2-a-agree` (T2)

- **Treść dozwolona:** Zgodność w zadaniu A: 96,1%.
- **Wartość / CI:** 96.09375
- **Estymator, skala:** κ Cohena; zgodność z jednym recenzentem (1 runda, reguły zamrożone); % zgodności
- **Próba N, dane:** 128; v0→v1
- **Status:** post hoc; **weryfikacja:** json
- **Źródło:** reports/tag-validation/A/summary.json :: agents.canonical_tag.agreement
- **Figura/tabela:** T2
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** —
- **Do weryfikacji przez człowieka:** nie

### `t2-a-kappa` (T2)

- **Treść dozwolona:** κ w zadaniu A: 0,960 (90% CI 0,928–0,984).
- **Wartość / CI:** 0.9602385685884692 / [0.9280404772315572, 0.9839899937460913] (90%)
- **Estymator, skala:** κ Cohena; zgodność z jednym recenzentem (1 runda, reguły zamrożone); κ
- **Próba N, dane:** 128; v0→v1
- **Status:** post hoc; **weryfikacja:** json
- **Źródło:** reports/tag-validation/A/summary.json :: agents.canonical_tag.kappa, kappa_ci90
- **Figura/tabela:** T2
- **Zakazane sformułowania:** zwalidowano z kilkoma adnotatorami, κ potwierdza słownik
- **Zastrzeżenie:** Przedział 90%, nie 95% (notatka H1 nie rozróżnia). κ mierzy zgodność z zamierzeniem codebooka, nie poprawność kategorii.
- **Do weryfikacji przez człowieka:** tak: nie w pełni ślepy jedyny recenzent

### `t2-a-weighted` (T2)

- **Treść dozwolona:** Zgodność ważona swipe'ami w zadaniu A: 99,97%.
- **Wartość / CI:** 99.96513723145146
- **Estymator, skala:** κ Cohena; zgodność z jednym recenzentem (1 runda, reguły zamrożone); % zgodności ważonej
- **Próba N, dane:** 128; v0→v1
- **Status:** post hoc; **weryfikacja:** json
- **Źródło:** reports/tag-validation/A/summary.json :: agreement_weighted
- **Figura/tabela:** T2
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** Dwa miejsca po przecinku, bo 1 miejsce dałoby 100,0%.
- **Do weryfikacji przez człowieka:** nie

### `t2-b-n` (T2)

- **Treść dozwolona:** Zadanie B (kategoryzacja tagów) walidowano na 68 pozycjach.
- **Wartość / CI:** 68
- **Estymator, skala:** κ Cohena; zgodność z jednym recenzentem (1 runda, reguły zamrożone); liczba pozycji
- **Próba N, dane:** 68; v0→v1
- **Status:** post hoc; **weryfikacja:** json
- **Źródło:** reports/tag-validation/B/summary.json :: n_items
- **Figura/tabela:** T2
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** —
- **Do weryfikacji przez człowieka:** nie

### `t2-b-agree` (T2)

- **Treść dozwolona:** Zgodność w zadaniu B: 86,8%.
- **Wartość / CI:** 86.76470588235294
- **Estymator, skala:** κ Cohena; zgodność z jednym recenzentem (1 runda, reguły zamrożone); % zgodności
- **Próba N, dane:** 68; v0→v1
- **Status:** post hoc; **weryfikacja:** json
- **Źródło:** reports/tag-validation/B/summary.json :: agents.proposed_category_claude.agreement
- **Figura/tabela:** T2
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** —
- **Do weryfikacji przez człowieka:** nie

### `t2-b-kappa` (T2)

- **Treść dozwolona:** κ w zadaniu B: 0,756 (90% CI 0,632–0,868).
- **Wartość / CI:** 0.7555910543130991 / [0.6324247875163015, 0.8677171244002871] (90%)
- **Estymator, skala:** κ Cohena; zgodność z jednym recenzentem (1 runda, reguły zamrożone); κ
- **Próba N, dane:** 68; v0→v1
- **Status:** post hoc; **weryfikacja:** json
- **Źródło:** reports/tag-validation/B/summary.json :: agents.proposed_category_claude.kappa, kappa_ci90
- **Figura/tabela:** T2
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** Przedział 90%.
- **Do weryfikacji przez człowieka:** tak: granica hobby/styl życia słabo zgodna

### `t2-b-weighted` (T2)

- **Treść dozwolona:** Zgodność ważona w zadaniu B: 92,3% wobec reguły ≥ 95%: reguła niespełniona.
- **Wartość / CI:** 92.31628313564232
- **Estymator, skala:** κ Cohena; zgodność z jednym recenzentem (1 runda, reguły zamrożone); % zgodności ważonej
- **Próba N, dane:** 68; v0→v1
- **Status:** post hoc; **weryfikacja:** json
- **Źródło:** reports/tag-validation/B/summary.json :: agreement_weighted, rule_weighted_agreement_pass=false
- **Figura/tabela:** T2
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** Kategorie pochodzą z decyzji końcowych recenzenta, nie z propozycji instrumentu.
- **Do weryfikacji przez człowieka:** nie

### `t2-threshold` (T2)

- **Treść dozwolona:** Reguła akceptacji: zgodność ważona ≥ 95%.
- **Wartość / CI:** 95.0
- **Estymator, skala:** κ Cohena; zgodność z jednym recenzentem (1 runda, reguły zamrożone); % zgodności ważonej
- **Próba N, dane:** None; v0→v1
- **Status:** post hoc; **weryfikacja:** json
- **Źródło:** reports/tag-validation/A/summary.json :: thresholds.agree_weighted
- **Figura/tabela:** T2
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** —
- **Do weryfikacji przez człowieka:** nie

### `t2-reviewer` (T2)

- **Treść dozwolona:** Referencją jest jeden recenzent, nie w pełni ślepy względem propozycji agentów; rzetelność oceny nieoszacowana.
- **Wartość / CI:** None
- **Estymator, skala:** κ Cohena; zgodność z jednym recenzentem (1 runda, reguły zamrożone); —
- **Próba N, dane:** None; v0→v1
- **Status:** post hoc; **weryfikacja:** json
- **Źródło:** docs/tag-validation/decisions.md (ostatnia sekcja); reports/tag-validation/*/summary.json :: reference='single reviewer, round 1'
- **Figura/tabela:** T2
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** Nie ma testu powtórnego.
- **Do weryfikacji przez człowieka:** tak: kto był recenzentem i jak ślepa była ocena

### `h3a-m1` (H3a)

- **Treść dozwolona:** M1 (GLMM, lme4): OR 1,13 (95% CI 1,03–1,25) dla niepustego bio odbiorcy.
- **Wartość / CI:** 1.1320282115497755 / [1.0277990059035584, 1.2468273119392659] (95%)
- **Estymator, skala:** GLMM, skrzyżowane losowe wyrazy wolne nadawcy i odbiorcy (lme4, Wald); OR
- **Próba N, dane:** 93717; v1
- **Status:** pre-rejestrowane; **weryfikacja:** json
- **Źródło:** reports/h3a/audit_results.json :: z1_trace.M1_lme4
- **Figura/tabela:** F5
- **Zakazane sformułowania:** bio powoduje prawe swipe'y
- **Zastrzeżenie:** Etykieta M1 w results.json to „brak oszacowania” (GPBoost bez SE); lme4 w audit_results.json (DISCREPANCIES D-07).
- **Do weryfikacji przez człowieka:** tak: lme4 jest warunkowy względem nadawcy i daje 1,13 (jak M2)

### `h3a-m2` (H3a)

- **Treść dozwolona:** M2 (pooled logit, SE dwustronne): OR 1,13 (95% CI 1,04–1,22).
- **Wartość / CI:** 1.1298951135491357 / [1.044313055871886, 1.2224906702486273] (95%)
- **Estymator, skala:** pooled logit, SE klastrowane dwustronnie (CGM); OR
- **Próba N, dane:** 93717; v1
- **Status:** pre-rejestrowane; **weryfikacja:** json
- **Źródło:** reports/h3a/audit_results.json :: z1_trace.M2
- **Figura/tabela:** F5
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** —
- **Do weryfikacji przez człowieka:** nie

### `h3a-m3` (H3a)

- **Treść dozwolona:** M3 (efekty stałe nadawcy, SE po odbiorcy): OR 1,19 (95% CI 1,07–1,32).
- **Wartość / CI:** 1.188562893895505 / [1.0700735477698156, 1.3201725766322192] (95%)
- **Estymator, skala:** logit z FE nadawcy, SE klastrowane po odbiorcy; OR
- **Próba N, dane:** 93717; v1
- **Status:** pre-rejestrowane; **weryfikacja:** json
- **Źródło:** reports/h3a/audit_results.json :: z1_trace.M3
- **Figura/tabela:** F5
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** Podpróba 76 665 obserwacji i 876 nadawców; poza regułą werdyktu.
- **Do weryfikacji przez człowieka:** tak: różnica M2 vs M3 (1,13 vs 1,19) nie ma przetestowanego wyjaśnienia

### `h3a-ame` (H3a)

- **Treść dozwolona:** Średni efekt krańcowy (M2): 1,9 p.p. (95% CI 0,7–3,1).
- **Wartość / CI:** 1.9014251377286537 / [0.6950226441722834, 3.107827631285024] (95%)
- **Estymator, skala:** M2, średni efekt krańcowy; p.p.
- **Próba N, dane:** 93717; v1
- **Status:** pre-rejestrowane; **weryfikacja:** json
- **Źródło:** reports/h3a/results.json :: verdict.ame_M2
- **Figura/tabela:** F5
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** —
- **Do weryfikacji przez człowieka:** nie

### `h3a-margin-lo` (H3a)

- **Treść dozwolona:** Margines praktycznego zera: OR od 0,905.
- **Wartość / CI:** 0.9048374180359595
- **Estymator, skala:** —; OR
- **Próba N, dane:** 93717; v1
- **Status:** pre-rejestrowane; **weryfikacja:** json
- **Źródło:** reports/h3a/audit_results.json :: z1_trace.M2.margin_or_lo
- **Figura/tabela:** F5
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** —
- **Do weryfikacji przez człowieka:** nie

### `h3a-margin-hi` (H3a)

- **Treść dozwolona:** … do 1,105.
- **Wartość / CI:** 1.1051709180756477
- **Estymator, skala:** —; OR
- **Próba N, dane:** 93717; v1
- **Status:** pre-rejestrowane; **weryfikacja:** json
- **Źródło:** reports/h3a/audit_results.json :: z1_trace.M2.margin_or_hi
- **Figura/tabela:** F5
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** —
- **Do weryfikacji przez człowieka:** nie

### `h3a-margin-log` (H3a)

- **Treść dozwolona:** Margines praktycznego zera na skali log OR: 0,1.
- **Wartość / CI:** 0.1
- **Estymator, skala:** —; log OR
- **Próba N, dane:** 93717; v1
- **Status:** pre-rejestrowane; **weryfikacja:** json
- **Źródło:** reports/h3a/results.json :: params.margin
- **Figura/tabela:** F5
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** —
- **Do weryfikacji przez człowieka:** nie

### `h3a-m2-hi90` (H3a)

- **Treść dozwolona:** Górna granica 90% CI dla M2 (1,207) przekracza górny margines, więc równoważność zeru nie zachodzi.
- **Wartość / CI:** 1.2071073789411406
- **Estymator, skala:** —; OR
- **Próba N, dane:** 93717; v1
- **Status:** pre-rejestrowane; **weryfikacja:** json
- **Źródło:** reports/h3a/audit_results.json :: z1_trace.M2.or_hi90, equiv=false
- **Figura/tabela:** F5
- **Zakazane sformułowania:** efekt praktycznie istotny
- **Zastrzeżenie:** „Potwierdzony” = różny od zera (dolna granica 95% CI > 1), a nie „większy niż pomijalny”: dolna granica 95% CI leży w marginesie.
- **Do weryfikacji przez człowieka:** tak: brzmienie etykiety końcowej (D-H3a-33)

### `h3a-m2-p` (H3a)

- **Treść dozwolona:** M2: p = 0,0024.
- **Wartość / CI:** 0.0023744623748664785
- **Estymator, skala:** M2; p
- **Próba N, dane:** 93717; v1
- **Status:** pre-rejestrowane; **weryfikacja:** json
- **Źródło:** reports/h3a/results.json :: main_table[M2].p
- **Figura/tabela:** F5
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** —
- **Do weryfikacji przez człowieka:** nie

### `h3a-mde` (H3a)

- **Treść dozwolona:** Minimalny wykrywalny efekt (M2): OR ≈ 1,12; oszacowanie leży tuż nad nim.
- **Wartość / CI:** 1.119099353900585
- **Estymator, skala:** M2; OR
- **Próba N, dane:** 93717; v1
- **Status:** pre-rejestrowane; **weryfikacja:** json
- **Źródło:** reports/h3a/results.json :: main_table[M2].mde_or
- **Figura/tabela:** F5
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** Ryzyko zawyżenia (przekleństwo zwycięzcy).
- **Do weryfikacji przez człowieka:** nie

### `h3a-s2a` (H3a)

- **Treść dozwolona:** W wariancie S2a (tylko swipe'y z wersją prior_version po obu stronach) OR spada do 1,06 (95% CI 0,97–1,16), przedział obejmuje 1.
- **Wartość / CI:** 1.0640698192458196 / [0.9719323457332553, 1.1649417628709862] (95%)
- **Estymator, skala:** M2; OR
- **Próba N, dane:** 47373; v1
- **Status:** pre-rejestrowane; **weryfikacja:** json
- **Źródło:** reports/figures/data/F5.json :: sens[S2a] (z results.json)
- **Figura/tabela:** F5b
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** Interpretacja „utrata mocy” nie tłumaczy spadku estymaty; M3 i lme4 w S2a zgodne z wynikiem głównym.
- **Do weryfikacji przez człowieka:** tak: interpretacja S2a

### `h3a-activity-m2` (H3a)

- **Treść dozwolona:** Po kontroli aktywności odbiorcy (log(1 + wysłane swipe'y)) OR (M2) spada do 1,10 (95% CI 1,02–1,18).
- **Wartość / CI:** 1.0967034577886314 / [1.0157098720088604, 1.1841555423171553] (95%)
- **Estymator, skala:** M2; OR
- **Próba N, dane:** 93717; v1
- **Status:** post hoc; **weryfikacja:** json
- **Źródło:** reports/h3a/audit_results.json :: z5[Z5_activity, M2]
- **Figura/tabela:** F5b
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** Aktywność potencjalnie endogeniczna (aktywni częściej piszą bio): kontrola sporna w obie strony.
- **Do weryfikacji przez człowieka:** tak: interpretacja kontroli aktywności

### `h3a-activity-lme4` (H3a)

- **Treść dozwolona:** W lme4 przedział po kontroli aktywności obejmuje 1: OR 1,09 (95% CI 0,99–1,21).
- **Wartość / CI:** 1.0934957753711134 / [0.9920602450005228, 1.2053028198442144] (95%)
- **Estymator, skala:** GLMM, lme4; OR
- **Próba N, dane:** 93717; v1
- **Status:** post hoc; **weryfikacja:** json
- **Źródło:** reports/h3a/audit_results.json :: z5[Z5_activity, M1_lme4]
- **Figura/tabela:** F5b
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** Wg oryginalnej reguły etykieta byłaby „nierozstrzygający”.
- **Do weryfikacji przez człowieka:** tak: jeden z najsilniejszych punktów do obrony

### `h3a-age-activity-lme4` (H3a)

- **Treść dozwolona:** Po kontroli wieku i aktywności (lme4): OR 1,11 (95% CI 1,00–1,22).
- **Wartość / CI:** 1.1050826382401417 / [1.0024823590755176, 1.2181836680557465] (95%)
- **Estymator, skala:** GLMM, lme4; OR
- **Próba N, dane:** 93717; v1
- **Status:** post hoc; **weryfikacja:** json
- **Źródło:** reports/h3a/audit_results.json :: z5[Z5_age_h1_activity, M1_lme4]
- **Figura/tabela:** F5b
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** —
- **Do weryfikacji przez człowieka:** nie

### `h3a-m4-eligible` (H3a)

- **Treść dozwolona:** Analiza w obrębie odbiorcy (M4) jest niewykonalna: tylko 17 odbiorców spełnia warunek ≥ 5 swipe'ów po każdej stronie zmiany bio.
- **Wartość / CI:** 17
- **Estymator, skala:** —; —
- **Próba N, dane:** 1359; v1
- **Status:** pre-rejestrowane; **weryfikacja:** json
- **Źródło:** reports/h3a/results.json :: m4.funnel.with_min_swipes_each_side
- **Figura/tabela:** Ograniczenia
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** Brak identyfikacji wewnątrz odbiorcy: związek może odzwierciedlać jakość lub aktywność profilu.
- **Do weryfikacji przez człowieka:** tak: największa luka identyfikacyjna

### `h3a-m4-threshold` (H3a)

- **Treść dozwolona:** Próg bramki wynosi 30 odbiorców.
- **Wartość / CI:** 30
- **Estymator, skala:** —; —
- **Próba N, dane:** None; v1
- **Status:** pre-rejestrowane; **weryfikacja:** json
- **Źródło:** reports/h3a/results.json :: m4.funnel.gate_threshold
- **Figura/tabela:** Ograniczenia
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** —
- **Do weryfikacji przez człowieka:** nie

### `h3a-m4-receivers` (H3a)

- **Treść dozwolona:** Z 1 359 odbiorców w próbie.
- **Wartość / CI:** 1359
- **Estymator, skala:** —; —
- **Próba N, dane:** None; v1
- **Status:** pre-rejestrowane; **weryfikacja:** json
- **Źródło:** reports/h3a/results.json :: m4.funnel.receivers_in_sample
- **Figura/tabela:** Ograniczenia
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** —
- **Do weryfikacji przez człowieka:** nie

### `h3a-m5` (H3a)

- **Treść dozwolona:** Długość bio (M5): OR na podwojenie długości 1,03 (95% CI 1,00–1,06); efekt znikomy i niestabilny.
- **Wartość / CI:** 1.0310289490196642 / [1.0041587477790102, 1.0586181677625908] (95%)
- **Estymator, skala:** M2; OR na podwojenie długości
- **Próba N, dane:** 93717; v1
- **Status:** pre-rejestrowane; **weryfikacja:** json
- **Źródło:** reports/h3a/results.json :: m5[M2].or_doubling
- **Figura/tabela:** Wyniki
- **Zakazane sformułowania:** dłuższe bio zwiększa szansę
- **Zastrzeżenie:** Bez werdyktu; główna część związku to sam fakt posiadania bio.
- **Do weryfikacji przez człowieka:** nie

### `h3a-m6` (H3a)

- **Treść dozwolona:** Przyrost predykcyjny bio (M6): ΔAUC 0,0034 (95% CI 0,0019–0,0050); praktycznie pomijalny.
- **Wartość / CI:** 0.003428476221969956 / [0.001887189041135301, 0.004987293913791978] (95%)
- **Estymator, skala:** CV po nadawcach, bootstrap po nadawcach (B=1000); ΔAUC
- **Próba N, dane:** 93717; v1
- **Status:** pre-rejestrowane; **weryfikacja:** json
- **Źródło:** reports/h3a/results.json :: m6.d_auc
- **Figura/tabela:** Wyniki
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** Opisowo, poza regułą werdyktu.
- **Do weryfikacji przez człowieka:** nie

### `h3a-m6-base` (H3a)

- **Treść dozwolona:** AUC bazowy w M6: 0,633.
- **Wartość / CI:** 0.6330933958874126
- **Estymator, skala:** CV po nadawcach; AUC
- **Próba N, dane:** 93717; v1
- **Status:** pre-rejestrowane; **weryfikacja:** json
- **Źródło:** reports/h3a/results.json :: m6.auc_base
- **Figura/tabela:** Wyniki
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** —
- **Do weryfikacji przez człowieka:** nie

### `h3a-sanity-ok` (H3a)

- **Treść dozwolona:** W teście na symulacji GLMM (GPBoost) SE były dostępne tylko w 12 z 20 dopasowań.
- **Wartość / CI:** 12
- **Estymator, skala:** GPBoost; liczba dopasowań
- **Próba N, dane:** 20; v1
- **Status:** pre-rejestrowane; **weryfikacja:** json
- **Źródło:** reports/h3a/results.json :: sanity.n_ok
- **Figura/tabela:** Ograniczenia
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** Wnioskowanie opiera się na lme4, który nie miał własnej walidacji; SE ok. 14% za małe w teście.
- **Do weryfikacji przez człowieka:** tak: zarzut o walidację SE

### `h3a-sanity-se-short` (H3a)

- **Treść dozwolona:** Średni SE był o 13,8% mniejszy niż empiryczne SD estymaty w teście symulacyjnym.
- **Wartość / CI:** 13.826479360347733
- **Estymator, skala:** GPBoost, symulacja; % niedoszacowania SE
- **Próba N, dane:** 12; v1
- **Status:** pre-rejestrowane; **weryfikacja:** json
- **Źródło:** reports/h3a/results.json :: 1 − sanity.mean_se_beta_bio / sanity.emp_sd_beta_bio (arytmetyka)
- **Figura/tabela:** Ograniczenia
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** 12 z 20 dopasowań; pokrycie z 20 powtórzeń bardzo niepewne.
- **Do weryfikacji przez człowieka:** tak

### `h3a-sanity-reps` (H3a)

- **Treść dozwolona:** Z 20 powtórzeń.
- **Wartość / CI:** 20
- **Estymator, skala:** —; —
- **Próba N, dane:** None; v1
- **Status:** pre-rejestrowane; **weryfikacja:** json
- **Źródło:** reports/h3a/results.json :: sanity.n_reps
- **Figura/tabela:** Ograniczenia
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** —
- **Do weryfikacji przez człowieka:** nie

### `h3a-labels-rule` (H3a)

- **Treść dozwolona:** Reguła etykiet: „potwierdzony” oznacza dolną granicę 95% CI > 1 (różny od zera), nie „większy niż pomijalny”.
- **Wartość / CI:** None
- **Estymator, skala:** —; —
- **Próba N, dane:** None; v1
- **Status:** pre-rejestrowane; **weryfikacja:** json
- **Źródło:** reports/h3a/audit_results.json :: z1_trace.M2.sig_pos_lo95_gt_0, lo95_above_margin=false; reports/figures/data/F5.json :: label_rule
- **Figura/tabela:** Metody
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** —
- **Do weryfikacji przez człowieka:** tak: brzmienie etykiety końcowej (D-H3a-33)

### `h3a-s8-or-F` (H3a)

- **Treść dozwolona:** Niepuste bio odbiorcy a prawy swipe wśród nadawców-kobiet (M2): OR 1,26 (95% CI 1,13–1,40).
- **Wartość / CI:** 1.25883180895529 / [1.132551731263889, 1.3991921777111442] (95%)
- **Estymator, skala:** M2 (pooled logit, SE klastrowane dwustronnie), podpróba wg płci nadawcy; OR
- **Próba N, dane:** 50241; v1
- **Status:** pre-rejestrowane (wrażliwość S8: prompt h3a-notebook-prompt.md, commit 5298c51, 2026-11-02; wyniki: commit e72f738, 2026-11-03); **weryfikacja:** json
- **Źródło:** reports/h3a/audit_results.json :: z3_by_sender_sex[spec=Z3_F, model=M2] (identyczne z reports/h3a/results.json :: s8.strata.F.M2)
- **Figura/tabela:** Wyniki (H3a), T3
- **Zakazane sformułowania:** wpływ, dotyczy tylko kobiet, dużo większy
- **Zastrzeżenie:** Eksploracyjnie, bez korekty wielokrotności (wiele specyfikacji). Szczegóły testu (łączny Wald, df = 2) ustalił agent jako [default] (D-H3a-19). Nadawców: 871; etykieta wg reguły: potwierdzony.
- **Do weryfikacji przez człowieka:** tak: interpretacja różnicy między płciami jest eksploracyjna

### `h3a-s8-or-M` (H3a)

- **Treść dozwolona:** Niepuste bio odbiorcy a prawy swipe wśród nadawców-mężczyzn (M2): OR 1,03 (95% CI 0,94–1,13).
- **Wartość / CI:** 1.030895541930993 / [0.9367820234229859, 1.134464146194801] (95%)
- **Estymator, skala:** M2 (pooled logit, SE klastrowane dwustronnie), podpróba wg płci nadawcy; OR
- **Próba N, dane:** 42621; v1
- **Status:** pre-rejestrowane (wrażliwość S8: prompt h3a-notebook-prompt.md, commit 5298c51, 2026-11-02; wyniki: commit e72f738, 2026-11-03); **weryfikacja:** json
- **Źródło:** reports/h3a/audit_results.json :: z3_by_sender_sex[spec=Z3_M, model=M2] (identyczne z reports/h3a/results.json :: s8.strata.M.M2)
- **Figura/tabela:** Wyniki (H3a), T3
- **Zakazane sformułowania:** wpływ, dotyczy tylko kobiet, dużo większy
- **Zastrzeżenie:** Eksploracyjnie, bez korekty wielokrotności (wiele specyfikacji). Szczegóły testu (łączny Wald, df = 2) ustalił agent jako [default] (D-H3a-19). Nadawców: 659; etykieta wg reguły: nierozstrzygający.
- **Do weryfikacji przez człowieka:** tak: interpretacja różnicy między płciami jest eksploracyjna

### `h3a-s8-interaction-coef` (H3a)

- **Treść dozwolona:** Współczynnik interakcji has_bio × płeć nadawcy (M względem F, skala log OR): −0,18.
- **Wartość / CI:** -0.18418900355795503
- **Estymator, skala:** pooled logit z interakcją, SE klastrowane dwustronnie; log OR
- **Próba N, dane:** 93717; v1
- **Status:** pre-rejestrowane (wrażliwość S8: prompt h3a-notebook-prompt.md, commit 5298c51, 2026-11-02; wyniki: commit e72f738, 2026-11-03); **weryfikacja:** json
- **Źródło:** reports/h3a/results.json :: s8.interaction.coef[has_bio:sender_sex=M]; se = 0.066
- **Figura/tabela:** Wyniki (H3a), T3
- **Zakazane sformułowania:** wpływ, dotyczy tylko kobiet, dużo większy
- **Zastrzeżenie:** Eksploracyjnie, bez korekty wielokrotności (wiele specyfikacji). Szczegóły testu (łączny Wald, df = 2) ustalił agent jako [default] (D-H3a-19). Plik z interakcją to results.json (nie audit_results.json).
- **Do weryfikacji przez człowieka:** tak: interakcja na skali logitowej; nie sprawdzono skali addytywnej

### `h3a-s8-interaction-p` (H3a)

- **Treść dozwolona:** Łączny test Walda interakcji (df = 2): p = 0,020.
- **Wartość / CI:** 0.02002316950078277
- **Estymator, skala:** łączny test Walda, pooled logit; p
- **Próba N, dane:** 93717; v1
- **Status:** pre-rejestrowane (wrażliwość S8: prompt h3a-notebook-prompt.md, commit 5298c51, 2026-11-02; wyniki: commit e72f738, 2026-11-03); **weryfikacja:** json
- **Źródło:** reports/h3a/results.json :: s8.interaction.p (wald_chi2 = 7.8217, df = 2)
- **Figura/tabela:** Wyniki (H3a), T3
- **Zakazane sformułowania:** wpływ, dotyczy tylko kobiet, dużo większy
- **Zastrzeżenie:** Eksploracyjnie, bez korekty wielokrotności (wiele specyfikacji). Szczegóły testu (łączny Wald, df = 2) ustalił agent jako [default] (D-H3a-19).
- **Do weryfikacji przez człowieka:** tak

### `h3a-s8-interaction-chi2` (H3a)

- **Treść dozwolona:** Statystyka χ² testu interakcji.
- **Wartość / CI:** 7.821730401806833
- **Estymator, skala:** łączny test Walda; χ²
- **Próba N, dane:** 93717; v1
- **Status:** pre-rejestrowane (wrażliwość S8: prompt h3a-notebook-prompt.md, commit 5298c51, 2026-11-02; wyniki: commit e72f738, 2026-11-03); **weryfikacja:** json
- **Źródło:** reports/h3a/results.json :: s8.interaction.wald_chi2
- **Figura/tabela:** Wyniki (H3a), T3
- **Zakazane sformułowania:** wpływ, dotyczy tylko kobiet, dużo większy
- **Zastrzeżenie:** Eksploracyjnie, bez korekty wielokrotności (wiele specyfikacji). Szczegóły testu (łączny Wald, df = 2) ustalił agent jako [default] (D-H3a-19).
- **Do weryfikacji przez człowieka:** nie

### `h3a-s8-O-senders` (H3a)

- **Treść dozwolona:** Grupa płci O: 28 nadawców, nie interpretowana (zbyt mało danych).
- **Wartość / CI:** 28
- **Estymator, skala:** M2; liczba nadawców
- **Próba N, dane:** 855; v1
- **Status:** nie interpretowana (post hoc audyt Z3); **weryfikacja:** json
- **Źródło:** reports/h3a/audit_results.json :: z3_by_sender_sex[Z3_O].n_senders; reports/h3a/results.json :: s8.strata.O.skipped
- **Figura/tabela:** Wyniki (H3a), T3
- **Zakazane sformułowania:** wpływ, dotyczy tylko kobiet, dużo większy
- **Zastrzeżenie:** Poniżej progu S8 (≥ 30 nadawców i ≥ 100 prawych); S8 pominął warstwę O, wynik pochodzi z audytu Z3 (M2 OR 1,27, CI obejmuje 1; M3 nie zbiega). Nie interpretowana.
- **Do weryfikacji przez człowieka:** nie

### `h3a-s8-O-swipes` (H3a)

- **Treść dozwolona:** Grupa płci O: 855 swipe'ów, nie interpretowana.
- **Wartość / CI:** 855
- **Estymator, skala:** M2; liczba swipe'ów
- **Próba N, dane:** 855; v1
- **Status:** nie interpretowana (post hoc audyt Z3); **weryfikacja:** json
- **Źródło:** reports/h3a/audit_results.json :: z3_by_sender_sex[Z3_O].n_obs
- **Figura/tabela:** Wyniki (H3a), T3
- **Zakazane sformułowania:** wpływ, dotyczy tylko kobiet, dużo większy
- **Zastrzeżenie:** Nie interpretowana.
- **Do weryfikacji przez człowieka:** nie

### `h3a-s8-sentence` (H3a)

- **Treść dozwolona:** Związek wydaje się silniejszy wśród nadawców-kobiet; to wynik eksploracyjny, bez korekty wielokrotności.
- **Wartość / CI:** None
- **Estymator, skala:** —; —
- **Próba N, dane:** None; v1
- **Status:** pre-rejestrowane (wrażliwość S8: prompt h3a-notebook-prompt.md, commit 5298c51, 2026-11-02; wyniki: commit e72f738, 2026-11-03); **weryfikacja:** json
- **Źródło:** reports/h3a/audit_results.json :: z3_by_sender_sex; reports/h3a/results.json :: s8
- **Figura/tabela:** Wyniki (H3a)
- **Zakazane sformułowania:** wpływ, dotyczy tylko kobiet, dużo większy
- **Zastrzeżenie:** Eksploracyjnie, bez korekty wielokrotności (wiele specyfikacji). Szczegóły testu (łączny Wald, df = 2) ustalił agent jako [default] (D-H3a-19). CI wśród nadawców-mężczyzn obejmuje 1, ale to nie dowodzi braku związku.
- **Do weryfikacji przez człowieka:** tak: eksploracyjne

### `lim-g1` (dane)

- **Treść dozwolona:** Ekspozycję wyznacza feed o nieznanym działaniu (G1): wyniki to zachowanie warunkowe na ekspozycji, nie preferencje ani przyczyny.
- **Wartość / CI:** None
- **Estymator, skala:** —; —
- **Próba N, dane:** None; v1
- **Status:** eksploracyjne; **weryfikacja:** notebook
- **Źródło:** notebooks/h2_demographics.md l. 29; docs/aggregation/*; reports/figures/captions.md
- **Figura/tabela:** Ograniczenia
- **Zakazane sformułowania:** preferują, wolą, premia, powoduje, wygrywa, dowodzi, decyzja o najmie
- **Zastrzeżenie:** —
- **Do weryfikacji przez człowieka:** nie

### `lim-right-swipe` (dane)

- **Treść dozwolona:** Prawy swipe nie jest decyzją o najmie ani matchem.
- **Wartość / CI:** None
- **Estymator, skala:** —; —
- **Próba N, dane:** None; v1
- **Status:** eksploracyjne; **weryfikacja:** tylko-notatka
- **Źródło:** docs/data-statement.md (Known limitations); H1 notatka §6(a)
- **Figura/tabela:** Ograniczenia
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** —
- **Do weryfikacji przez człowieka:** nie

### `lim-one-reviewer` (dane)

- **Treść dozwolona:** Tagi klasyfikował jeden recenzent, a specyfikację zmieniano po obejrzeniu wyników (audyt, walidacja tagów).
- **Wartość / CI:** None
- **Estymator, skala:** —; —
- **Próba N, dane:** None; v1
- **Status:** eksploracyjne; **weryfikacja:** tylko-notatka
- **Źródło:** docs/aggregation/h1-notatka-do-preprintu.md §9; docs/tag-validation/decisions.md
- **Figura/tabela:** Ograniczenia
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** —
- **Do weryfikacji przez człowieka:** tak

### `lim-data-version` (dane)

- **Treść dozwolona:** Graf liczono na wersji danych v0 (plik niezweryfikowany względem v0 i v1); H1, H2 i H3a używają v1. Wersje różnią się tylko kolumnami pochodnymi od tagów.
- **Wartość / CI:** None
- **Estymator, skala:** —; —
- **Próba N, dane:** None; v0/v1
- **Status:** eksploracyjne; **weryfikacja:** json
- **Źródło:** reports/figures/captions.md F1/F4/F6; docs/data-contract-v1.md; reports/h1/v1_diff_vs_v0.json
- **Figura/tabela:** Dane, Ograniczenia
- **Zakazane sformułowania:** —
- **Zastrzeżenie:** —
- **Do weryfikacji przez człowieka:** tak: SHA parquetu grafu (1f0bb5b1…) nie pasuje do v0 ani v1
