# Zarys prezentacji (M2, red teaming)

Status: **zaakceptowany** (Faza 1); zbudowany w Fazie 2 (stan po budowie niżej). Struktura A–F jest zadana przez zespół; zmieniam tylko to, co opisano w „Do decyzji".
Liczby na slajdach tylko przez `deck/claims.json` (id z `docs/preprint/claims.yaml`). Pozycje `tylko-notatka` (`g-b-explanations`, `g-c-withdrawn`, `lim-right-swipe`, `lim-one-reviewer`) nie wchodzą.
Skróty statusu: K konfirmacyjne, PR pre-rejestrowane, PH post hoc, E eksploracyjne, W wstępne.

## Slajdy główne (18)

| # | Komunikat (jedno zdanie) | Czas | Zawartość | Źródła | Punkt metodologii |
|---|---|---|---|---|---|
| 1 | Prawy swipe wiąże się głównie ze skłonnościami węzłów, nie z deklarowanym dopasowaniem. | 45 s | Pytanie badawcze, H1, H2, H3a, strumień grafowy, teza w jednym zdaniu; mapa pięciu modułów u dołu. | `main.tex` §1; `lim-g1` | Jawna teza i granice (G1) od początku. |
| 2 | Mamy zachowanie młodej, studenckiej próby, nie decyzję o najmie. | 45 s | Źródło (eksport RentFriends, anonimizowany), 6 tabel; jest: profile, swipe'y, matche, metadane rozmów; nie ma: decyzji o najmie, treści wiadomości, zdjęć; prywatność: agregaty, komórki ≥ 5. | `d-swipes-all`, `d-swipes-profile`, `d-share-1820`, `d-bio-empty`; `docs/data-statement.md` | Granice danych podane przed wynikami. |
| 3 | Próby i wersje danych są jawne, wykluczenia ustalone z góry. | 40 s | T1 (natywna tabela): `d-swipes-all` → profile → bez Hyderabadu → próby wieku, H1, płci, grafu; v0 vs v1 i ich skutek (zmieniają się tylko kolumny pochodne od tagów). | `d-swipes-nohyd`, `d-hyd-accounts`, `d-hyd-swipes`, `d-swipes-age`, `d-swipes-h1`, `d-sex-sample`, `d-pairs`, `d-matches`, `d-v1-interests-changed`; `docs/data-contract-v1.md` | Lejek i wersjonowanie; sumy kontrolne v0/v1. |
| 4 | Mierzymy swipe A→B z cechami z dnia swipe'a i znamy granice tej miary. | 45 s | Schemat „droga od danych do wniosku" (dane → wykluczenia → as-of → próby → modele → odporność → rejestr); operacjonalizacja; reguła as-of i jej granica (rozdzielczość do dnia); G1, prawy swipe ≠ decyzja o najmie. | `d-asof-first-sender`; `lim-g1`; `docs/codebook.md` | Operacjonalizacja, as-of bez informacji z przyszłości. |
| 5 | Ten sam użytkownik jest w wielu parach, więc każdy wynik ma niepewność liczoną po klastrach. | 50 s | Klastry dwustronne i bootstrap po nadawcach/odbiorcach; walidacja po nadawcach; pooled jako główny i GLMM jako druga skala (wybór po obejrzeniu wyników, przyznany wprost); język warunkowy; statusy K/PR/PH/E i co znaczą. | `h2-glmm-scale`, `h2-var-sender`, `h2-var-receiver`; `HUMAN_REVIEW.md` #1, #8 | Niezależność obserwacji; uczciwość co do wyboru estymatora. |
| 6 | Instrument AI zwalidowaliśmy względem człowieka; zadanie B nie przeszło, więc zdecydował człowiek. | 55 s | T2 (natywna tabela): κ, zgodność, reguła akceptacji, zadanie A spełnione, B niespełnione; jeden recenzent jako jawna słabość; ujawnienie AI (kto, do czego, incydenty); odtwarzalność (sumy kontrolne, cache, rejestr + lint liczb, polecenia). | `t2-a-n`, `t2-a-agree`, `t2-a-kappa`, `t2-a-weighted`, `t2-b-n`, `t2-b-agree`, `t2-b-kappa`, `t2-b-weighted`, `t2-threshold`; `docs/tag-validation/decisions.md`; `docs/ai-disclosure.md` | Walidacja instrumentu AI; ślad procesu. |
| 7 | Skłonności węzłów to punkt odniesienia, a protokół chroni przed wyciekiem. | 45 s | **Jak badamy** (graf): dlaczego M1 jest punktem odniesienia dla „struktury"; M0–M3; protokoły P1 i P2; zabezpieczenia: kolumny wyciekowe poza cechami, foldy po parach, brak krawędzi testowych w grafie treningowym, baseline z permutacją ≈ log 2; M4 wycofany. | `g-m4-withdrawn`; `tests/graph/test_graph.py` (`test_no_forbidden_columns_in_features`, `test_pair_fold_no_leakage`, `test_p1_no_test_edge_in_train_adjacency`, `test_permutation_baseline_near_log2`); `DISCREPANCIES.md` D-10 | Poprawnie: testy przecieku. Słabość: brak CI i P2 dla drabiny. |
| 8 | Dodanie skłonności nadawców i odbiorców obniża błąd najmocniej. | 50 s | **Co wyszło**: F1, kroki 1–3 (patrz „Do decyzji" 1); chip W + v0; „czego to nie znaczy": nie struktura gustów, AUC z P1 nie dotyczy nowego użytkownika. | `g-naive`, `g-m0`, `g-m1`, `g-m2`, `g-m3`, `g-step-m0-m1`, `g-step-m1-m3`, `g-auc-m1-p1`; `F1_s1..s3.svg`; `captions.md` F1 | — |
| 9 | Ponad skłonności zostaje nadwyżka matchów, ale z czterema nierozróżnionymi wyjaśnieniami. | 50 s | **Metoda + wynik na jednym slajdzie**: uniwersum = wszystkie pary z obustronną decyzją (bez selekcji po wyniku); oczekiwane matche z M1 w cross-fittingu po parach; node bootstrap. Wynik: F6 (ostatni krok), chip E + v0; kalibracja p̂ niesprawdzona. | `d-pairs`, `g-obs-matches`, `g-exp-matches`, `g-ratio`, `g-obs-share`, `g-exp-share`, `g-calib-threshold`, `g-single-swipe`; `F6_s3.svg`; `GAPS.md` #5 | Poprawnie: uniwersum bez selekcji po wyniku. Słabość: kalibracja p̂. |
| 10 | Różnice płci i wieku liczymy na stawkach i modelu z kontrolami, z klastrami po nadawcy i odbiorcy. | 45 s | **Jak badamy** (H2): macierz stawek z bootstrapem po nadawcach; pooled z kontrolami i GLMM jako druga skala (OR warunkowe, nie replikacja); kierunek różnicy wieku zamiast „podobieństwa"; walidacja po nadawcach i odbiorcach; status: płeć E, wiek PH. | `h2-glmm-scale`; `docs/h2/audit-fixes-2026-11-10.md` (Z2, Z3, Z4b, Z4d); `HUMAN_REVIEW.md` #6, #7 | Poprawnie: błąd własnego kodu (null w CV) znaleziony i naprawiony przed wynikami (Z4d). Słabość: założenie identyfikacyjne rozbicia płci. |
| 11 | Stawka prawych swipe'ów jest wyższa dla profili F u obu grup nadawców. | 40 s | **Co wyszło**: F2 (kroki 1–3, patrz „Do decyzji" 1); chip E + v1; luki bez przedziału; „czego to nie znaczy": nie wskazuje, czyje profile są chciane (G1). | `h2-rate-FF`, `h2-rate-FM`, `h2-rate-MF`, `h2-rate-MM`, `h2-gap-F`, `h2-gap-M`, `h2-gap-diff`, `d-sex-sample`, `d-sex-O`; `F2_s1..s3.svg` | — |
| 12 | Stawka maleje dla starszych odbiorców; to kierunek różnicy, nie podobieństwo wieku. | 40 s | **Co wyszło**: F3 (ostatni krok), chip PH + v1; sufit pasma 18–20; „czego to nie znaczy": nie replikacja H1, nie preferencja rówieśników. | `h2-age-rate-0..3`, `h2-or-older-by-1`, `h2-or-older-by-2plus`, `h2-or-younger-by-1`, `d-share-1820`; `F3_s3.svg` | — |
| 13 | Kryterium dla H1 ustaliliśmy przed wynikami i wyszło w kierunku przeciwnym. | 45 s | **Jak badamy** (H1): bloki po trzy zmienne; przyrost ΔLL z bootstrapem klastrowym; kryterium z karty M1; tasowanie odbiorców; walidacja po nadawcach; 12 scenariuszy; wrażliwość na słownik tagów. | `h1-sens12`, `h1-shuffle-null`, `h1-dictionary-dependence`; `docs/h1/audit-fixes-2026-11-08.md` (Z1, Z5, Z8a, Z9); `HUMAN_REVIEW.md` #9, #10 | Poprawnie: kontrole identyczne we wszystkich blokach (Z1). Słabość: ΔLL zawyża dowód; słownik tagów po obejrzeniu wyników. |
| 14 | H1 niepotwierdzona: po uwzględnieniu wieku styl życia dodaje niewiele. | 45 s | **Co wyszło**: F7 (ostatni krok), chip K/PH + v1; stosunek styl życia/zainteresowania nierozstrzygnięty; „czego to nie znaczy": nie wniosek, że styl życia jest bez znaczenia (duże braki w polach; liczba bez wpisu w rejestrze, więc bez niej). | `h1-crit-diff`, `h1-share-age`, `h1-share-ls`, `h1-share-int`, `h1-auc-gain-last`, `h1-shuffle-obs`, `h1-shuffle-null`, `h1-ratio-v1`, `h1-ratio-v0`, `d-lifestyle-missing`; `F7_s2.svg` | — |
| 15 | Dla H3a z góry ustaliliśmy regułę etykiet, margines i moc, i wiemy, czego nie da się zidentyfikować. | 45 s | **Jak badamy** (H3a): reguła etykiet pre-rejestrowana; margines praktycznego zera i MDE; M1–M3; wrażliwość S1–S8; M4 niewykonalne (identyfikacja w obrębie odbiorcy). | `h3a-labels-rule`, `h3a-margin-lo`, `h3a-margin-hi`, `h3a-mde`, `h3a-m4-eligible`, `h3a-m4-threshold`, `h3a-m4-receivers`, `h3a-sanity-ok`, `h3a-sanity-reps`; `docs/h3a/audit-fixes-2026-11-09.md` (Z1, Z5) | Poprawnie: ślad etykiety wobec reguły (Z1, `label_trace`). Słabość: symulacja SE tylko dla GPBoost. |
| 16 | Związek bio z prawym swipe'em jest niezerowy, jego wielkość niepewna i maleje po kontroli aktywności. | 40 s | **Co wyszło**: F5 (ostatni krok), chip PR + v1; „czego to nie znaczy": związek, nie efekt; bez identyfikacji w obrębie odbiorcy. | `h3a-m1`, `h3a-m2`, `h3a-m3`, `h3a-ame`, `h3a-m2-hi90`, `h3a-activity-m2`, `h3a-activity-lme4`, `h3a-s2a`; `F5_s3.svg` | — |
| 17 | Wyniki układają się w jedną tezę: skłonności, potem demografia, potem słabe dopasowanie. | 45 s | Tabela pięciu modułów: pytanie, wynik jednym zdaniem, status (K/PR/PH/E/W), wersja danych; powrót do tezy. | `g-step-m0-m1`, `g-ratio`, `h2-gap-F`, `h2-or-older-by-1`, `h1-crit-diff`, `h3a-m2` (+ statusy z rejestru) | Spójność tezy z poziomem dowodu. |
| 18 | Znamy swoje słabe punkty i wiemy, co poprawiliśmy. | 50 s | Lewa kolumna: 5 miejsc z `RUBRIC_CHECK.md` (po jednym zdaniu + odesłanie). Prawa: samokontrola, tylko pozycje z plików w repo: M4 wycofany (D-10), analiza lig wycofana (GAPS #2, D-13), rozbieżności (`DISCREPANCIES.md`), poprawki audytów H1/H2/H3a (Z3 H1: kierunek zamiast podobieństwa; Z4d H2; Z1 H3a). | `RUBRIC_CHECK.md`; `DISCREPANCIES.md`; `GAPS.md`; `docs/{h1,h2,h3a}/audit-fixes-*.md`; `docs/tag-validation/decisions.md` | Jawne słabości i ślad poprawek. |

**Suma: 820 s = 13 min 40 s** (cel 14 min). Czasy: M (metoda) = 7, 10, 13, 15; R (wynik) = 8, 11, 12, 14, 16; 9 mieszany.

## Kontrola kryterium (d): połowa czasu na dane i metodologię

| Grupa | Slajdy | Czas |
|---|---|---|
| Dane + metodologia ogólna | 2–6 | 235 s |
| „Jak badamy" w modułach | 7, 10, 13, 15 | 180 s |
| Metodologia na slajdzie 9 (połowa) | 9 | ok. 25 s |
| **Razem** | | **ok. 440 s = 54% z 820 s** (bez slajdu 9: 51%) |

Każdy moduł wyników ma przed sobą własny slajd metodologii, z wyjątkiem wzajemności (slajd 9, zgodnie z promptem).

## Bonus i zapas (poza czasem)

| Slajd | Zawartość | Źródła |
|---|---|---|
| Bonus: ciekawostka z toru badań | `F4_poc.svg` z czerwonym znacznikiem „ROBOCZE: znany błąd mapowania indeksów, nie interpretujemy kształtu krzywej"; pomysł (czy szansa odwzajemnienia maleje z różnicą pożądania); bez wniosków i bez liczb z krzywej; oznaczony jako nieobjęty preprintem, analiza wycofana. | `F4_poc.svg`; `GAPS.md` #2, #3; `DISCREPANCIES.md` D-13 |
| Zapas 1 | T3, rejestr statusów analiz (natywna tabela z `claims.json`). | `main.tex` T3; `claims.json` |
| Zapas 2–6 | Po jednym slajdzie na każde z pięciu miejsc z `RUBRIC_CHECK.md` (zarzut, uczciwa odpowiedź, odsyłacz): (1) graf bez CI/P2 i wersja danych, (2) H3a wielkość i aktywność, (3) estymator po wyniku i wiele specyfikacji, (4) instrument AI i słownik tagów, (5) wiek: sufit i brak replikacji. | `RUBRIC_CHECK.md`; `HUMAN_REVIEW.md` |
| Zapas 7 | Rozbieżności danych (tabela D-01..D-16). | `DISCREPANCIES.md` |

## Do decyzji (proszę o rozstrzygnięcie razem z akceptacją)

1. **Strony vs slajdy.** Kroki F1 i F2 (3 + 3 strony) dają 22 strony PDF przy 18 slajdach logicznych. Proponuję liczyć slajdy logicznie (kroki to „buildy" jednego slajdu), z limitem 18 dla numeracji i czasu. Alternatywa: F1 w 3 krokach, F2 tylko ostatni krok (20 stron).
2. **Pozycje z promptu bez pełnego śladu w repo** (w prompcie jest „co nie ma śladu w repo, nie wchodzi"):
   - „Wykluczenia ustalone z góry (Hyderabad)": ślad w audycie H1 (Z8a: G6, D6 jako pre-rejestrowane scenariusze) i `data-statement.md`; zostaje.
   - „Statystyki liczone w foldzie" (slajd 7): w testach `tests/graph/` nie ma testu tej własności; pomijam to zdanie, chyba że wskażecie kod.
   - „`pkill` jako incydent" (slajd 6): wzmianka jest w `main.tex` i `ai-disclosure.md`; w audit-fixes H1 widać tylko `uv run --active`. Użyję tego, co jest w `audit-fixes-2026-11-08.md` (`--active`, `uv.lock`), `pkill` dopiero po potwierdzeniu w `docs/h1/rebase-v1-2026-11-09.md`.
3. **Chipy statusu przy H1.** W rejestrze `h1-crit-diff` to konfirmacyjne, a udziały bloków (`h1-share-*`) to post hoc. Na slajdzie 14 pokażę oba chipy (K dla kryterium, PH dla udziałów).
4. **Tekst na slajdzie 9 i 18 o analizie lig:** `g-c-withdrawn` jest `tylko-notatka`, więc nie używam jego liczb ani brzmienia. Opieram się na `GAPS.md` #2 i D-13, gdzie błąd jest „prawdopodobny, wymaga decyzji zespołu", nie potwierdzony. Slajd powie „znany błąd mapowania" tylko w znaczniku „ROBOCZE", zgodnie z promptem.
5. **`claims.json` bez `ci` dla wpisów bez przedziału:** helper zwraca pusty ciąg; check liczb nie dopuści ręcznie wpisanych zamienników.

## Stan po budowie (decyzje zespołu i odstępstwa)

Decyzje zespołu: (1) F1 w trzech krokach, F2 tylko ostatni krok: **20 stron głównych przy 18 slajdach**; (2) `pkill` pominięty; (3) slajd 14 pokazuje oba chipy (K i PH).

| Element | Stan |
|---|---|
| Strony PDF | 20 głównych (18 slajdów; F1 ma 3 strony) + 1 bonus + 8 zapasu (Z1 T3, Z2 do Z6 zarzuty, Z7 rozbieżności, Z8 definicje wrażliwości H3a) = 29 |
| Suma czasu | 820 s (13 min 40 s), bez zmian względem zarysu |
| Odstępstwa | (a) chip „wstępne" (W) dla grafu wpisany ręcznie (rejestr ma „eksploracyjne", „wstępne" pochodzi z T3 w `main.tex`); (b) „statystyki liczone w foldzie" pominięte (brak testu); (c) zdanie o brakach 74 do 81% pominięte (brak wpisu w rejestrze, `d-lifestyle-missing` nie ma wartości); (d) F4 ma dwa czerwone oznaczenia (jedno z SVG, jedno dodane nad wykresem); (e) tabela rozbieżności (Z7) bez liczb, bo liczby spoza rejestru nie wchodzą na slajdy |
