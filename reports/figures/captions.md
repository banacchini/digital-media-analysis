# Szkice podpisów (reports/figures)

Wersja `paper`: podpis składa się w LaTeX, rysunek nie ma tytułu. Wersja `slide`: tytuł-komunikat w rysunku.

## F1: Drabina modeli grafu

**Pokazuje.** logLoss (mniej = lepiej) modeli prawego swipe'a: naiwnego (stała równa odsetkowi prawych), M0 (cechy pary), M1 (M0 + propensje nadawcy i odbiorcy), M2 (M1 + interakcja nadawca×odbiorca), M3 (LightGCN). Liczby przy krokach to różnice logLoss między sąsiednimi modelami (M0→M1 −0,1827; M1→M2 −0,0359; M2→M3 −0,0036). Oś obcięta (punkty, nie słupki). M4 pominięty (identyczny z M1, wycofany).

**Estymator i skala.** Modele dopasowane przez trening i ewaluację w protokole P1 (transduktywnym; krawędzie podzielone w obrębie nadawców, więc propensje nadawców są znane z innych swipe'ów; ewaluacja na krawędziach, gdzie oba węzły mają ≥ 5 krawędzi treningowych). Skala: logLoss.

**Próba.** N = 92 754 swipe'y (1 525 nadawców, 1 354 odbiorców).

**Status.** Wstępny, bez przedziałów ufności i bez protokołu P2 dla drabiny; kryterium z prerejestracji (CI bez zera) nie zostało zweryfikowane. Skrócony trening (100 epok), mniejsza siatka hiperparametrów.

**Dane.** v0 (hasz zamrożenia danych grafu nie zgadza się z plikiem v0; wersja niezweryfikowana).

**Czego to NIE znaczy.** Nie znamy gustów i nie jest to struktura preferencji: M1 przejmuje stałe skłonności węzłów (kto swipe'uje, kogo się pokazuje), a AUC 0,90 pochodzi z P1 i nie oznacza trafności dla nowego użytkownika.

**Źródło.** `reports/graph/numbers.json` (`results_a`, `funnel`); kod `src/rentfriends/viz/f1_ladder.py`.

## F3: Kierunek różnicy wieku

**Pokazuje.** (a) Odsetek prawych swipe'ów nadawców z pasma 18–20 wg różnicy pasm wieku odbiorca − nadawca: to samo pasmo 20,5%, starszy o 1 pasmo 13,7%, o 2 pasma 9,5%, o 3 pasma 6,6%; przedziały 95% z bootstrapu po nadawcach; linia przerywana to odsetek w całej próbie (20,6%). Młodszych odbiorców brak (sufit pasma 18–20), więc lewa część osi jest zakreskowana. (b) Ilorazy szans (OR, skala log, linia odniesienia na 1) z kontrolami (para płci, miasto): starszy o 1 pasmo 0,67 [0,59; 0,74], starszy o 2+ pasma 0,41 [0,33; 0,50], młodszy o 1 pasmo 0,92 [0,82; 1,04].

**Estymator i skala.** (a) Stawki surowe, nieważone dodatkowo, bez kontroli. (b) Pooled logit, SE klastrowane dwustronnie (nadawca, odbiorca), OR na skali log.

**Próba.** N = 93 717 swipe'ów w obu panelach (1 538 nadawców, 1 359 odbiorców). Stawki z cache H1 (`age_res`) i H2 (`z2_matrix`) pokrywają się co do 0,1 p.p. W tej samej próbie (H1: 92 754) OR w moście H1→H2 bez kontroli wynosi 0,62 i podajemy go tylko w tekście.

**Status.** Post hoc (audyt); specyfikacja wieku zgodna z kartą M1. Nie jest to niezależna replikacja H1 (to samo dane, inne kontrole).

**Dane.** v1.

**Czego to NIE znaczy.** To nie jest wniosek o podobieństwie wieku: nie widać wyższej stawki dla młodszego odbiorcy, próba jest zdominowana przez pasmo 18–20, a pokazana zależność dotyczy kierunku różnicy, nie podobieństwa. Wersja bez kontroli (0,62) jest tylko w tekście.

**Źródło.** `data/interim/h2/z2_matrix-*.pkl`, `data/interim/h2/z2_bridge-*.pkl` (krok 4), kontrola `data/interim/h1_notebook/<sha12>/age_res.pkl`; kod `src/rentfriends/viz/f3_age.py`.

## F2: Para płci

**Pokazuje.** Odsetek prawych swipe'ów wg płci nadawcy (oś X) i płci odbiorcy (dwie serie) z przedziałami 95% z bootstrapu po nadawcach: F→F 20,0 [17,4; 23,0], F→M 8,5 [6,2; 11,1], M→F 29,6 [24,8; 34,5], M→M 19,9 [16,2; 24,0]. Luka odbiorca F − odbiorca M: 11,5 p.p. u nadawców F i 9,7 p.p. u nadawców M (różnice punktowe, bez przedziału). Linia kropkowana: średnia F/M (20,4%).

**Estymator i skala.** Stawki surowe, ważone swipe'ami (odsetek = prawe / wszystkie swipe'y w komórce), skala procentowa; bez kontroli.

**Próba.** N = 91 598 swipe'ów z płcią F lub M po obu stronach. Płeć O jest poza wykresem (2 697 swipe'ów z O po którejkolwiek stronie; komórki za małe do wnioskowania, np. O→O n = 21).

**Status.** Eksploracyjne (macierz stawek widziana przed sformułowaniem H2; specyfikacja pre-rejestrowana, dane nie).

**Dane.** v1.

**Czego to NIE znaczy.** To nie jest wskazanie, czyje profile są chciane: to zachowanie wśród profili pokazanych przez feed (G1). Luki w p.p. są podobne u obu płci nadawców, więc nie opisujemy tego jako efektu własnej płci nadawcy.

**Źródło.** `data/interim/h2/z1_matrix-*.pkl`; kod `src/rentfriends/viz/f2_sex.py`.

## F5: Staranność bio (H3a)

**Pokazuje.** (a) Iloraz szans (OR, skala log, linia odniesienia na 1) dla niepustego bio odbiorcy w trzech estymatorach: M1 (GLMM, lme4) 1,13 (1,03–1,25), M2 (pooled logit, SE dwustronne) 1,13 (1,04–1,22), M3 (efekty stałe nadawcy, SE po odbiorcy) 1,19 (1,07–1,32); szare pasmo to margines praktycznego zera (OR 0,905–1,105). Średni efekt krańcowy (M2): 1,90 p.p. (0,70–3,11). (b) Wrażliwość M2: S1–S7, kontrola aktywności odbiorcy, wiek + aktywność, słownik tagów v1, z przedziałami 95%; wyróżnione S2a (1,06; 0,97–1,16; przedział obejmuje 1) i kontrola aktywności (1,10). Przerywana niebieska linia: M2 główny. S7 ma tylko M2 (M3 nie zbiega). (c) Mały panel pomocniczy: OR dla niepustego bio w M2 osobno dla nadawców F (1,26; 1,13–1,40; 871 nadawców) i M (1,03; 0,94–1,13; 659 nadawców); grupa O pominięta (28 nadawców). Nie zmienia to głównej liczby (AME M2 = 1,90 p.p.). Definicje S2b, S3, S5, S6 nie są podane w repozytorium, więc oznaczono je identyfikatorami.

**Estymator i skala.** OR na skali log; estymator podany przy każdym wierszu w panelu a. AME na skali punktów procentowych.

**Próba.** N = 93 717 swipe'ów (1 538 nadawców, 1 359 odbiorców).

**Status.** Panel c: eksploracyjne, bez korekty wielokrotności; interakcja has_bio × płeć nadawcy była zaplanowana jako S8 (decision-log D-H3a-19 i D-H3a-28, gdzie S8 ma oznaczenie „default agenta”), a estymaty w warstwach pochodzą z audytu Z3 (post hoc); p interakcji = 0,020 (test Walda, df = 2). Panele a i b: reguła i modele M1–M3 pre-rejestrowane; S1–S7 pre-rejestrowana wrażliwość; kontrola aktywności i słownik tagów to analizy post hoc (audyt). „Potwierdzony" w regule oznacza różny od zera (dolna granica 95% CI > 1), a nie „większy niż pomijalny": dolna granica 95% CI leży wewnątrz marginesu.

**Dane.** v1.

**Czego to NIE znaczy.** To związek, nie efekt: bio nie jest wykazaną przyczyną prawych swipe'ów (zachowanie warunkowe na ekspozycji, G1; brak identyfikacji wewnątrz odbiorcy). Prawy swipe nie jest decyzją o najmie. Po kontroli aktywności odbiorcy związek maleje do ok. 1,10.

**Źródło.** `reports/h3a/audit_results.json` (`z1_trace`, `z5`), `reports/h3a/results.json` (`sensitivity_table`, `a5`); kod `src/rentfriends/viz/f5_bio.py`.

## F6: Wzajemność ponad propensje (graf)

**Pokazuje.** Matche obserwowane (482) i oczekiwane przy niezależności decyzji (341,8) w 7 715 parach z decyzją obu stron; stosunek 1,410 (95% CI 1,268–1,544, node bootstrap). Oczekiwane = Σ p̂_AB·p̂_BA po parach, p̂ z M1 w cross-fittingu. Słupki od zera. Wersji z pięcioma koszykami szansy nie ma, bo dane koszyków nie leżą na dysku.

**Estymator i skala.** Liczby matchy (skala liniowa) i ich stosunek. CI nie obejmuje niepewności p̂, a kalibracja p̂ w tym uniwersum nie została sprawdzona (nadwyżka zniknęłaby przy zaniżeniu p̂ o ok. 19% w każdym kierunku).

**Próba.** 7 715 nieuporządkowanych par, w których zapisano swipe'y obu stron; 246 matchy z jednym swipe'em poza próbą.

**Status.** Eksploracyjne (brak kryterium w prerejestracji).

**Dane.** v0 (hasz zamrożenia danych grafu nie zgadza się z plikiem v0; wersja niezweryfikowana).

**Czego to NIE znaczy.** Nadwyżka nie wskazuje wspólnego gustu ani wzajemności jako przyczyny. Zgadza się z czterema nierozróżnionymi wyjaśnieniami: wspólny gust, mechanizm feedu (G1), błędna kalibracja p̂, selekcja par (obustronna ekspozycja nielosowa).

**Źródło.** `reports/graph/numbers.json` (`results_b`); kod `src/rentfriends/viz/f6_reciprocity.py`.

## F4: Krzywa wzajemności (fallback, plik `paper/F4_league_FALLBACK.png`)

**Pokazuje.** Istniejący wykres z notebooka (c), wstawiony bez zmian: P(B→A prawy swipe | A→B prawy swipe) wg różnicy percentyla pożądania D(B) − D(A) w 10 koszykach równoliczności, z pasmem 95% z node bootstrapu. Wartości krzywej nie leżą na dysku, więc nie powstał wykres we wspólnym stylu ani wersja z licznościami koszyków i przedziałami Wilsona.

**Niezgodność ze stylem.** Rysunek ma własną kolorystykę, tytuł wewnątrz, kropki dziesiętne i obcięty zakres osi Y; nie ma liczności par w koszykach ani przedziałów Wilsona. Pasmo CI jest szerokie.

**Ostrzeżenie o analizie.** W kodzie analizy (c) identyfikatory użytkowników w parach (kody nadawców) są mapowane przez słownik pożądania kluczowany kodami odbiorców, więc D(A) i D(B) mogą dotyczyć innych profili niż zamierzone. Do czasu poprawki i powtórzenia analizy nie należy wnioskować z kształtu krzywej (GAPS #2).

**Estymator i skala.** Odsetki empiryczne w koszykach; D(u) = percentyl efektu odbiorcy z M1 w cross-fittingu.

**Próba.** Pary z obustronną decyzją (7 715 par w uniwersum); krzywa dotyczy par z A→B prawy swipe.

**Status.** Eksploracyjne i opisowe, bez oszacowania mocy: brak widocznego spadku nie oznacza braku spadku.

**Dane.** v0 (hasz zamrożenia danych grafu nie zgadza się z plikiem v0; wersja niezweryfikowana).

**Czego to NIE znaczy.** To nie replikacja ani obalenie wyników Brucha i Newmana: nasze dane to swipe'y (tani sygnał), ich dane to wiadomości (kosztowny sygnał). Krzywa jest warunkowana na prawym swipe'ie A→B i obustronnej ekspozycji (G1, G15).

**Źródło.** `reports/graph/fig_league_reciprocate.png`; kod `src/rentfriends/viz/f4_fallback.py`.

---

# Wersje slajdowe (Typst): `typst/F{n}_s{k}.svg`

Nowe figury slajdowe (viewBox 1600×900, kroki kumulatywne o identycznej geometrii) powstają z tych samych liczb co `paper/` i `slide/`; wartości pochodne są w `data/F{n}_slides.json` i w kontroli liczb (`F1S`–`F7S`). Zdanie-komunikat jest w nagłówku, zastrzeżenia w stopce. Wariant `paper` nie był w tym zadaniu zmieniany.

- **F1** (3 kroki). Komunikat: „Prawy swipe przewidują propensje węzłów, nie cechy pary”. Słupki = skok logLoss względem zgadywania (0,510); 0,011 / 0,194 / 0,230 / 0,234 to wartości **obliczone** (logLoss naiwnego − logLoss modelu). „17×” = iloraz skoków M1 / M0, **obliczony**. Bez CI, protokół P1, dane v0 (niezweryfikowane), wstępne.
- **F2** (3 kroki). Kropki 10×10 = stawka zaokrąglona do pełnych na 100 (20, 9, 30, 20); dokładne stawki i 95% CI z cache. Luki 11,5 i 9,7 p.p. to różnice punktowe bez CI. Płeć O poza figurą (2 697 swipe'ów). Eksploracyjne, dane v1.
- **F3** (3 kroki). Mapa 4×4 stawek (cache H2 `z2_matrix`), wiersz 18–20 w ramce; komórki n < 5 byłyby maskowane (żadna nie jest). „66% swipe'ów dotyczy profili 18–20” to udział swipe'ów w macierzy (65,6%), a nie unikalnych profili (patrz GAPS #14). OR z kontrolami w stopce. Post hoc, dane v1.
- **F5** (3 kroki). „+1,9 p.p.” (AME, M2) z 95% CI 0,7–3,1; pasmo pomijalności ±1,5 p.p. pochodzi ze specyfikacji zadania, nie z cache (GAPS #15). Lista wrażliwości M2 to OR z 95% CI na osi OR z pasmem marginesu 0,905–1,105. Związek, nie efekt.
- **F6** (3 kroki). Tablice 40×25 kropek = na 1000 par (44 oczekiwane, 62 obserwowane, zaokrąglone; 18 kropek nadwyżki w kolorze akcentu). Stosunek 1,41 [1,27; 1,54], node bootstrap, eksploracyjne, dane v0.
- **F7** (2 kroki). Udział w sumie przyrostów ΔLL (definicja `mean` z `blocks_vi.csv`): wiek 90,6%, styl życia 5,5%, zainteresowania 3,9%. Różnica ΔLL styl życia − (wiek + zainteresowania) = −524,1 [−905,6; −323,4] jest z definicji `first` (GAPS #16). To przyrost dopasowania, nie procent wyjaśnionej wariancji. Wariantu `paper` nie robiono.
- **F4** (`typst/F4_poc.svg`, tylko slajd). Istniejący PNG z notebooka (c) bez zmian, z czerwonym znacznikiem „ROBOCZE”. Wyłącznie slajd „ciekawostka z toru badań”, nigdy w preprincie; bez wniosków i bez liczb z krzywej.
