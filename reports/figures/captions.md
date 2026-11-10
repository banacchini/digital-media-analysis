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
