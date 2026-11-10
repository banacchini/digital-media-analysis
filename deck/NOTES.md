# Notatki prelegenta

Szkic do redakcji przez zespół: punkty, nie proza. Liczby podajemy z rejestru (`docs/preprint/claims.yaml`), tu tylko jako id. Budowa: `scripts/refresh_deck.sh`.
Kolejność modułów wynika z tezy: skłonności węzłów, wzajemność, płeć i wiek, styl życia, bio.

## Slajd 1: Cel i teza (45 s)

- Pytanie: co wiąże się z prawym swipe'em w aplikacji do szukania współlokatorów.
- Trzy hipotezy (H1 styl życia, H2 płeć i wiek, H3a staranność bio) i strumień grafowy (skłonności węzłów, wzajemność).
- Teza: skłonności węzłów, potem demografia pary, potem deklarowane dopasowanie.
- Wszystko warunkowo na ekspozycji (G1): to nie przyczyna i nie decyzja o najmie.
- Mapa u dołu to kolejność, w której pokażemy pięć badań.

**Przejście:** zanim wyniki, powiedzmy, na czym stoimy: dane.

**Jeśli zapytają:** *Dlaczego „wynik negatywny" jest wynikiem?* Kryterium H1 było zapisane przed wynikami i wyszło w kierunku przeciwnym (`h1-crit-diff`); to nie dowód braku znaczenia stylu życia, bo pomiar ma duże braki (`lim-data-version`, slajd 14).

## Slajd 2: Dane (45 s)

- Anonimizowany eksport RentFriends, sześć tabel; skala w `d-swipes-all` i `d-swipes-profile`.
- Młoda, studencka, polska próba, samowybrana (`d-share-1820`).
- Jest: profile i ich wersje, swipe'y, matche, metadane rozmów. Nie ma: decyzji o najmie, treści wiadomości, zdjęć.
- Prywatność: tylko agregaty, komórki ≥ 5, zero `bio` i identyfikatorów.

**Przejście:** z tej bazy robimy próby, i to wszystko jawnie.

**Jeśli zapytają:** *Czy dane są reprezentatywne?* Nie: samowybrana, studencka próba; wnioski dotyczą tych danych (`docs/data-statement.md`, „Known limitations"). *Czy bio było czytane?* Nie; wyłącznie agregaty (`docs/ai-disclosure.md`).

## Slajd 3: Lejek i próby, T1 (40 s)

- Lejek od wszystkich swipe'ów do prób analiz: `d-swipes-all` do `d-swipes-nohyd`, potem próby wieku, H1, płci i grafu.
- Wykluczenie kont z Hyderabadu było pre-rejestrowanym scenariuszem (G6/D6, `docs/h1/audit-fixes-2026-11-08.md` Z8a).
- v0 i v1 różnią się tylko kolumnami pochodnymi od tagów (`docs/data-contract-v1.md`).
- Graf liczono na v0, którego pliku nie umiemy zweryfikować względem sum kontrolnych (D-06).

**Przejście:** teraz jak mierzymy.

**Jeśli zapytają:** *Skąd różne N w różnych badaniach?* Z jednego lejka: każdy krok jest w tabeli (`docs/h1/audit-fixes-2026-11-08.md` Z8b; `d-swipes-age`, `d-swipes-h1`). *Czemu graf na v0?* Patrz `DISCREPANCIES.md` D-06, to jawna słabość.

## Slajd 4: Jak mierzymy (45 s)

- Jednostka: skierowany swipe A→B na profil; wynik: prawy swipe.
- Reguła as-of: cechy z wersji profilu z dnia swipe'a, bez informacji z przyszłości.
- Granica as-of: czas znamy do dnia (`d-asof-first-sender`: dla tej części swipe'ów jest to pierwsza wersja profilu nadawcy).
- Granice interpretacji: feed wyznacza ekspozycję (G1), prawy swipe nie jest decyzją o najmie.
- Schemat po lewej to droga od danych do wniosku; każdy krok ma ślad w repo.

**Przejście:** jak chronimy się przed błędami.

**Jeśli zapytają:** *Co jeśli profil zmieniono tego samego dnia?* To granica rozdzielczości do dnia (`docs/data-statement.md`, „Day-level time resolution"). *Skąd wiecie o feedzie?* Nie wiemy, jak działa: dlatego G1 i język warunkowy (`lim-g1`).

## Slajd 5: Jak chronimy się przed błędami (50 s)

- Ten sam użytkownik jest w wielu parach: błędy klastrowane po nadawcy i odbiorcy, bootstrap po obu stronach, walidacja po nadawcach.
- Efekt nadawcy jest duży (`h2-var-sender`), więc ignorowanie klastrów zawyżałoby pewność.
- Pooled jako estymator główny, GLMM jako druga skala (inne OR, nie replikacja).
- Mówimy wprost: pooled wybraliśmy po obejrzeniu wyników.
- Statusy K, PR, PH, E opisują specyfikację, nie dane.

**Przejście:** jeden z naszych instrumentów to AI; jak go sprawdziliśmy.

**Jeśli zapytają:** *Czemu pooled?* Konserwatywne przedziały przy braku losowych nachyleń; to decyzja po wyniku, więc do obrony, nie ustalenie (`HUMAN_REVIEW.md` #1, `h2-glmm-scale`). *Czemu OR z GLMM są dalej od 1?* To OR warunkowe, inna wielkość (`HUMAN_REVIEW.md` #8).

## Slajd 6: Instrument AI i uczciwość procesu, T2 (55 s)

- Tagi klasyfikował agent AI; walidacja względem jednego recenzenta (`t2-a-*`, `t2-b-*`).
- Zadanie A przeszło regułę; zadanie B nie (`t2-b-weighted` wobec `t2-threshold`), więc kategorie to decyzje człowieka.
- Jawna słabość: jeden recenzent, nie w pełni ślepy (`t2-reviewer` w rejestrze, `docs/tag-validation/decisions.md` sekcja 5); κ mierzy zgodność z codebookiem, nie poprawność.
- Ujawnienie AI: `docs/ai-disclosure.md`, logi w `logs/ai/`; incydent z audytu H1: `uv run --active` usunął i odtworzył środowisko wirtualne, `uv.lock` przeliczony i cofnięty (`docs/h1/audit-fixes-2026-11-08.md`, sekcja 5).
- Odtwarzalność: sumy kontrolne v0 i v1, cache, rejestr twierdzeń z lintem liczb.

**Przejście:** od ogółu do pięciu badań; zaczynamy od grafu.

**Jeśli zapytają:** *Kto był recenzentem?* Jedna osoba z zespołu, runda 1, bez testu powtórnego (`decisions.md`, nagłówek). *Czy ludzie weryfikowali resztę kodu?* Nie w pełni; pola przeglądu w audytach są częściowo puste (`HUMAN_REVIEW.md` #20).

## Slajd 7: Graf, jak badamy (45 s)

- Pytanie: ile niosą skłonności nadawców i odbiorców ponad cechy pary.
- Drabina M0 do M3; M1 jest punktem odniesienia, bo M2 i M3 mogą uczyć się interakcji cech lub odtwarzać feed.
- Zabezpieczenia przed wyciekiem: kolumny wyciekowe poza cechami, foldy po parach, brak krawędzi testowych w grafie treningowym, baseline z permutacją; wszystko w testach.
- Status: wstępny, bez CI i P2; M4 wycofany (`g-m4-withdrawn`).
- Poprawnie: testy przecieku. Słabość: brak CI i P2, v0.

**Dowód „poprawnie":** `tests/graph/test_graph.py` (`test_no_forbidden_columns_in_features`, `test_pair_fold_no_leakage`, `test_p1_no_test_edge_in_train_adjacency`, `test_permutation_baseline_near_log2`).

**Przejście:** zobaczmy drabinę.

**Jeśli zapytają:** *Czy M4 to błąd?* Zgodny z M1 do czwartego miejsca po przecinku, nie identyczny; diagnozy nie ma (`DISCREPANCIES.md` D-10). *Czy statystyki są liczone w foldzie?* Tego nie pokazujemy: w `tests/graph/` nie ma na to testu.

## Slajd 8: Graf, co wyszło (50 s, trzy strony F1)

- Krok 1: cechy pary dają mały skok względem zgadywania (`g-naive`, `g-m0`).
- Krok 2: skłonności węzłów (M1) dają największy skok (`g-m1`, `g-step-m0-m1`).
- Krok 3: interakcje i LightGCN dodają niewiele (`g-step-m1-m2`, `g-step-m2-m3`, `g-step-m1-m3`).
- AUC M1 pochodzi z P1 (`g-auc-m1-p1`) i nie dotyczy nowego użytkownika (zimny start: `g-auc-m1-p2`).
- Wynik wstępny, dane v0.

**Przejście:** czy po skłonnościach zostaje coś wzajemnego.

**Jeśli zapytają:** *Czy to struktura gustów?* Nie: M1 przejmuje skłonności węzłów (`captions.md` F1). *Gdzie przedziały?* Nie policzone (`GAPS.md` #6).

## Slajd 9: Wzajemność ponad skłonności (50 s)

- Uniwersum: wszystkie pary z obustronną decyzją (`d-pairs`), nie tylko matche, żeby nie selekcjonować po wyniku.
- Oczekiwane matche z M1 w cross-fittingu po parach; przedział z node bootstrapu.
- Wynik: obserwowane do oczekiwanych `g-ratio` (`g-obs-matches`, `g-exp-matches`).
- Eksploracyjny; cztery nierozróżnione wyjaśnienia: gust, feed, kalibracja p̂, selekcja par.
- Kalibracja p̂ niesprawdzona; nadwyżka znikłaby przy zaniżeniu o `g-calib-threshold`.

**Dowód „poprawnie":** `reports/graph/numbers.json` (`results_b`), `reports/figures/captions.md` (F6).

**Przejście:** przechodzimy do cech pary: najpierw płeć i wiek.

**Jeśli zapytają:** *Czy bootstrap odnawia modele?* Nie wiemy na pewno; to pytanie otwarte (`HUMAN_REVIEW.md` #4). *Jak sprawdzić kalibrację?* Wymaga zapisanych OOF, których nie ma na dysku (`GAPS.md` #4, #5).

## Slajd 10: Płeć i wiek, jak badamy (45 s)

- Pytanie: czy stawka zależy od pary płci i od kierunku różnicy wieku.
- Macierz stawek z bootstrapem po nadawcach; pooled z kontrolami; GLMM jako druga skala.
- Kierunek różnicy wieku zamiast „podobieństwa"; walidacja po nadawcach i po odbiorcach.
- Status: płeć eksploracyjna, wiek post hoc, nie replikacja H1.
- Poprawnie: błąd własnego kodu (model zerowy w CV) wykryty i naprawiony przed wynikami. Słabość: rozbicie płci wymaga założenia symetrii.

**Dowód „poprawnie":** `docs/h2/audit-fixes-2026-11-10.md`, wiersz Z4d.

**Przejście:** najpierw płeć.

**Jeśli zapytają:** *Czemu nie rozbijacie na popularność profili i własną płeć?* Wymaga nietestowalnego założenia symetrii (`HUMAN_REVIEW.md` #6, wiersz Z1 w audycie H2).

## Slajd 11: Płeć, co wyszło (40 s)

- Profile F mają wyższą stawkę u obu grup nadawców (`h2-rate-FF`, `h2-rate-FM`, `h2-rate-MF`, `h2-rate-MM`).
- Luki (`h2-gap-F`, `h2-gap-M`) są podobne u obu płci nadawców i podane bez przedziału.
- Eksploracyjne: macierz widzieliśmy przed hipotezą. Dane v1.
- To zachowanie wśród profili pokazanych przez feed, nie wskazanie, czyje profile są chciane.

**Przejście:** teraz wiek.

**Jeśli zapytają:** *Gdzie CI luk?* Nie policzone (`GAPS.md` #7). *A płeć O?* Poza modelami, komórki zbyt małe (`d-sex-O`).

## Slajd 12: Wiek, co wyszło (40 s)

- Stawka nadawców 18–20 maleje wraz z wiekiem odbiorcy (`h2-age-rate-0` do `h2-age-rate-3`).
- Z kontrolami: starszy o jedno pasmo `h2-or-older-by-1`, o dwa i więcej `h2-or-older-by-2plus`, młodszy `h2-or-younger-by-1` bez wykrytej różnicy.
- To kierunek różnicy, nie podobieństwo wieku; młodszych odbiorców brakuje (sufit 18–20, `d-share-1820`).
- Post hoc, te same dane co H1, więc nie replikacja.

**Przejście:** a co z deklarowanym stylem życia.

**Jeśli zapytają:** *Mechanizm?* Nieznany; nie twierdzimy go (`HUMAN_REVIEW.md` #7). *Czemu różni się od H1 (`h1-or-older-by-1`)?* Inne kontrole (płeć, miasto); most w `h2-or-bridge-*`, rozbieżność D-01.

## Slajd 13: Styl życia, jak badamy (45 s)

- Pytanie: czy zgodność stylu życia wiąże się z prawym swipe'em silniej niż wiek i zainteresowania.
- Bloki wiek, styl życia, zainteresowania z identycznymi kontrolami; przyrost ΔLL z bootstrapem klastrowym.
- Kryterium zapisane w karcie M1 przed wynikami; tasowanie odbiorców; walidacja po nadawcach; 12 scenariuszy (`h1-sens12`).
- Słabość: ΔLL zakłada niezależne swipe'y; słownik tagów zmieniony po obejrzeniu wyników.
- Poprawnie: identyczne kontrole we wszystkich blokach (wcześniej brakowało ich w jednym).

**Dowód „poprawnie":** `docs/h1/audit-fixes-2026-11-08.md`, wiersz Z1 oraz sekcja 0 (odtworzenie liczb przed zmianami).

**Przejście:** wynik.

**Jeśli zapytają:** *Czemu ΔLL?* Mierzy przyrost dopasowania, nie wyjaśnioną wariancję; zawyża dowód, dlatego patrzymy też na przedziały, tasowanie i walidację (`HUMAN_REVIEW.md` #10).

## Slajd 14: Styl życia, co wyszło (45 s)

- Kryterium: różnica przyrostów `h1-crit-diff`, kierunek przeciwny: H1 niepotwierdzona.
- Wiek to większość sumy przyrostów (`h1-share-age`); styl życia i zainteresowania razem mało (`h1-share-ls-int`).
- Poza próbą styl życia jako ostatni blok niemal nic nie dodaje (`h1-auc-gain-last`); sygnał jest większy niż po tasowaniu, lecz po wieku praktycznie bezużyteczny (`h1-shuffle-obs`, `h1-shuffle-null`).
- Stosunek stylu życia do zainteresowań nierozstrzygnięty: `h1-ratio-v1` wobec `h1-ratio-v0`.
- Chipy: K dla kryterium, PH dla udziałów bloków.

**Przejście:** ostatnie badanie: staranność bio.

**Jeśli zapytają:** *Czy styl życia jest bez znaczenia?* Nie wynika to z wyniku: pola mają duże braki (`d-lifestyle-missing`). *Słownik tagów?* Wynik zależy od niego i od jednego recenzenta (`h1-dictionary-dependence`).

## Slajd 15: Bio, jak badamy (45 s)

- Pytanie: czy niepuste bio odbiorcy wiąże się z prawym swipe'em.
- Trzy estymatory: M1 (GLMM), M2 (pooled), M3 (efekty stałe nadawcy).
- Z góry: reguła etykiet, margines praktycznego zera (`h3a-margin-lo`, `h3a-margin-hi`), minimalny wykrywalny efekt (`h3a-mde`), wrażliwość S1–S8.
- „Potwierdzony" znaczy tylko: dolna granica 95% CI powyżej 1 (`h3a-labels-rule`).
- Słabość: M4 niewykonalne (`h3a-m4-eligible` wobec `h3a-m4-threshold`).
- Definicje S1–S8 i scenariuszy dodanych po audycie: slajd zapasowy Z8.

**Dowód „poprawnie":** `docs/h3a/audit-fixes-2026-11-09.md`, wiersz Z1 (ślad etykiety wobec reguły, flaga marginesu).

**Przejście:** wynik.

**Jeśli zapytają:** *Czemu M2 i M3 się różnią?* Nie mamy testowanego wyjaśnienia (`HUMAN_REVIEW.md` #11). *Czy S8 było pre-rejestrowane?* Plan sprzed wyników, szczegóły testu ustalił agent (`DISCREPANCIES.md` D-16).

## Slajd 16: Bio, co wyszło (40 s)

- OR w trzech estymatorach: `h3a-m1`, `h3a-m2`, `h3a-m3`; średni efekt krańcowy `h3a-ame`.
- Związek niezerowy, ale wielkość niepewna: górna granica 90% CI (`h3a-m2-hi90`) przekracza margines, a oszacowanie leży tuż nad MDE.
- Po kontroli aktywności maleje (`h3a-activity-m2`, `h3a-activity-lme4`); kontrola jest potencjalnie endogeniczna.
- Chipy: PR dla modeli, PH dla kontroli aktywności.

**Przejście:** zbierzmy wyniki.

**Jeśli zapytają:** *Czy bio to efekt?* Nie: związek, bez identyfikacji w obrębie odbiorcy; może to być jakość lub aktywność profilu (`RUBRIC_CHECK.md` #2).

## Slajd 17: Co łączy wyniki (45 s)

- Pięć modułów, wynik jednym zdaniem, status i wersja danych (z rejestru).
- Najpierw skłonności węzłów, potem demografia pary, potem słabe deklarowane dopasowanie.
- Graf jest wstępny i na v0; reszta na v1.
- Wszystko warunkowo na ekspozycji; nie przyczyna i nie decyzja o najmie.

**Przejście:** na koniec: gdzie jesteśmy słabi.

**Jeśli zapytają:** *Czemu teza opiera się na wstępnym wyniku grafu?* Wspiera ją niezależnie duży efekt nadawcy w GLMM na v1 (`h2-var-sender`); to wskazówka, nie dowód (`RUBRIC_CHECK.md` #1).

## Slajd 18: Słabości i samokontrola (50 s)

- Pięć miejsc, które sami wskazujemy (`RUBRIC_CHECK.md`): graf, H3a, estymator po wyniku, instrument AI, wiek.
- Wycofane: M4 (D-10), analiza lig (`GAPS.md` #2, D-13).
- Poprawione: rozbieżności zapisane w `DISCREPANCIES.md`; wiek w H1 jako kierunek (audit-fixes H1, Z3); błąd modelu zerowego w H2 (audit-fixes H2, Z4d).
- Zapraszamy do ataku na te punkty; mamy odpowiedzi w części zapasowej.

**Jeśli zapytają:** odsyłamy do slajdów zapasowych Z2 do Z6 (po jednym na każde z pięciu miejsc) i Z7 (rozbieżności).

## Bonus B i zapas Z1–Z8 (poza czasem)

- **B (ciekawostka):** F4 z oznaczeniem ROBOCZE: znany błąd mapowania indeksów, nie interpretujemy kształtu krzywej. Pomysł: czy szansa odwzajemnienia maleje z różnicą pożądania. Bez wniosków i bez liczb z krzywej; poza preprintem; źródło: `GAPS.md` #2, #3, `DISCREPANCIES.md` D-13. Błąd jest „prawdopodobny, wymaga decyzji zespołu", nie potwierdzony.
- **Z1:** T3, rejestr statusów analiz. **Z2 do Z6:** pięć zarzutów z `RUBRIC_CHECK.md` z uczciwą odpowiedzią. **Z7:** rozbieżności danych. **Z8:** definicje scenariuszy wrażliwości H3a (S1–S8 z `docs/prompts/h3a-notebook-prompt.md` §8; dodane po audycie z `docs/prompts/fix-h3a-prompt-v2.md` Z4, Z5; kontrola aktywności i wiek jak w H1 to PH).

## Tabela czasów

| Slajd | Temat | Czas (s) |
|---|---|---|
| 1 | Cel i teza | 45 |
| 2 | Dane | 45 |
| 3 | Lejek i próby (T1) | 40 |
| 4 | Jak mierzymy | 45 |
| 5 | Jak chronimy się przed błędami | 50 |
| 6 | Instrument AI i uczciwość procesu (T2) | 55 |
| 7 | Graf: jak badamy | 45 |
| 8 | Graf: F1 (trzy strony) | 50 |
| 9 | Wzajemność: metoda i wynik | 50 |
| 10 | Płeć i wiek: jak badamy | 45 |
| 11 | Płeć: F2 | 40 |
| 12 | Wiek: F3 | 40 |
| 13 | Styl życia: jak badamy | 45 |
| 14 | Styl życia: F7 | 45 |
| 15 | Bio: jak badamy | 45 |
| 16 | Bio: F5 | 40 |
| 17 | Co łączy wyniki | 45 |
| 18 | Słabości i samokontrola | 50 |
| | **Suma** | **820 s (13 min 40 s)** |

Dane i metodologia (slajdy 2 do 6 oraz „jak badamy" 7, 10, 13, 15): 415 s, czyli 51% czasu; z połową slajdu 9: ok. 54%.

## Dowody punktów „poprawnie" (kryterium e)

| Moduł | Poprawnie | Dowód |
|---|---|---|
| Graf (slajd 7) | testy przecieku i baseline z permutacją | `tests/graph/test_graph.py` |
| Wzajemność (slajd 9) | uniwersum bez selekcji po wyniku | `reports/graph/numbers.json` (`results_b`), `d-pairs` |
| Płeć i wiek (slajd 10) | błąd własnego kodu naprawiony przed wynikami | `docs/h2/audit-fixes-2026-11-10.md`, Z4d |
| Styl życia (slajd 13) | identyczne kontrole w blokach | `docs/h1/audit-fixes-2026-11-08.md`, Z1 i sekcja 0 |
| Bio (slajd 15) | ślad etykiety wobec reguły | `docs/h3a/audit-fixes-2026-11-09.md`, Z1 |
