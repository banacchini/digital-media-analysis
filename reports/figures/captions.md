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

**Czego to NIE znaczy.** Nie że ludzie „wolą podobny wiek": nie widać wyższej stawki dla młodszego odbiorcy, próba jest zdominowana przez pasmo 18–20, a pokazany efekt to kierunek różnicy, nie podobieństwo. Wersja bez kontroli (0,62) jest tylko w tekście.

**Źródło.** `data/interim/h2/z2_matrix-*.pkl`, `data/interim/h2/z2_bridge-*.pkl` (krok 4), kontrola `data/interim/h1_notebook/<sha12>/age_res.pkl`; kod `src/rentfriends/viz/f3_age.py`.

## F2: Para płci

**Pokazuje.** Odsetek prawych swipe'ów wg płci nadawcy (oś X) i płci odbiorcy (dwie serie) z przedziałami 95% z bootstrapu po nadawcach: F→F 20,0 [17,4; 23,0], F→M 8,5 [6,2; 11,1], M→F 29,6 [24,8; 34,5], M→M 19,9 [16,2; 24,0]. Luka odbiorca F − odbiorca M: 11,5 p.p. u nadawców F i 9,7 p.p. u nadawców M (różnice punktowe, bez przedziału). Linia kropkowana: średnia F/M (20,4%).

**Estymator i skala.** Stawki surowe, ważone swipe'ami (odsetek = prawe / wszystkie swipe'y w komórce), skala procentowa; bez kontroli.

**Próba.** N = 91 598 swipe'ów z płcią F lub M po obu stronach. Płeć O jest poza wykresem (2 697 swipe'ów z O po którejkolwiek stronie; komórki za małe do wnioskowania, np. O→O n = 21).

**Status.** Eksploracyjne (macierz stawek widziana przed sformułowaniem H2; specyfikacja pre-rejestrowana, dane nie).

**Dane.** v1.

**Czego to NIE znaczy.** Nie że ktoś „woli" kobiety: to zachowanie wśród profili pokazanych przez feed (G1). Luki w p.p. są podobne u obu płci nadawców; wzrost „premii" widać dopiero na skali logitowej, więc nie opisujemy tego jako efektu własnej płci.

**Źródło.** `data/interim/h2/z1_matrix-*.pkl`; kod `src/rentfriends/viz/f2_sex.py`.
