# Notatka: strumień grafowy (RentFriends, AMC)

**Cel notatki:** wejście do sesji agregującej wyniki wszystkich strumieni i ustalającej, co trafia do preprintu i prezentacji.
**Stan na:** 2026-11-10.
**Źródła:** `docs/graph/{prereg,data-contract,open-questions,ai-disclosure}.md`, notebooki `graph_{a,b,c}_*-rendered.md`, wklejony `git log`, wynik `pytest tests/graph -v`. Wykresów (PNG) nie widziałem, znam tylko ich nazwy i markdown. Liczby poniżej pochodzą wyłącznie z tych źródeł.
**Ogólny status:** wszystkie wyniki są **wstępne lub eksploracyjne**. Żaden nie ma CI zgodnego z prereg, a notebook (a) nie ma P2.

---

## 1. Kontekst

- Pytania strumienia (prereg §1): **(a)** czy struktura grafu swipe'ów niesie informację o `y_right` ponad cechy pary i propensje węzłów; **(b)** czy matche w parach z decyzją obu stron przewyższają Σ p̂_AB·p̂_BA; **(c)** czy widać „ligi pożądania" (Bruch i Newman 2018, dane: wiadomości, nie swipe'y).
- Jednostka: skierowana krawędź A→B (nadawca, odbiorca). Dla (b) i (c): nieuporządkowana para {A,B} z oboma swipe'ami.
- Graf dwudzielny: ten sam użytkownik ma dwa węzły (nadawca, odbiorca).
- Dane: zamrożony `h1_analysis_dataset.parquet`, SHA-256 `1f0bb5b1…f3d771` (weryfikowany przy imporcie).
- Kryterium prereg dla (a): ΔlogLoss (najlepszy z M2–M4 minus M1) ≤ −0,002 **i** 95% CI bootstrapu bez zera. Dla (b) i (c) prereg **nie ma kryteriów**, więc są eksploracyjne.
- Prereg: według listy commitów PR #9 (potwierdził Dominik) jest starszy niż commity z kodem. PR #9 został zsquashowany (`7917ff7 Feat/graph (#9)`), więc w `git log` na main kolejność jest zatarta. Pisać: „prereg zarejestrowany przed uruchomieniem M2–M4 (wg historii PR #9)".

---

## 2. Dane i kontrola jakości

**Lejek (nb (a) §1):**

| Krok | N |
|---|---|
| Wiersze h1 | 94 295 |
| Po complete-case | 92 754 |
| Unikalni nadawcy | 1 525 |
| Unikalni odbiorcy | 1 354 |
| Prawe swipe'y (`y_right=1`) | 19 208 (20,7%) |
| Pary z decyzją obu stron | 7 715 |
| Zrekonstruowane matche | 482 |

Z `data-contract.md`: 116 414 swipe'ów ogółem, 95 144 na profile, 0 self-swipe'ów, 94 295 w h1.

**Testy (`pytest tests/graph`): 8/8 PASSED:** `p1_no_test_edge_in_train_adjacency`, `permutation_baseline_near_log2`, `no_forbidden_columns_in_features`, `forbidden_columns_raises`, `pair_fold_no_leakage`, `pair_fold_all_indices_covered`, `p1_eval_mask_excludes_cold_nodes`, `build_pair_features_no_nan`.

**Kolumny wyciekowe (nie są cechami):** `sender_right_rate`, `sender_total_swipes`, `is_extreme_user`, `is_low_activity`, `match`. Statystyki stopni liczone w foldzie z krawędzi treningowych. `bio` i `user_key` nie są używane.

**Uwagi (do rozstrzygnięcia lub opisania jako ograniczenia):**

1. **Wersja danych niepotwierdzona.** `#10 Fix/h1 rebase v1` jest nowsze niż `#9 Feat/graph`, a kontrakt grafu wskazuje `h1_analysis_dataset.parquet` bez `_v1`. Wykonane `sha256sum` dotyczyło pliku `docs/data-contract-v1.md`, nie parquetu. Do zrobienia: porównać SHA parquetu użytego w grafie z SHA zapisanym w treści `data-contract-v1.md`. Do tego czasu spójność z H1/H2/H3a jest niepotwierdzona. Hashe `swipes.parquet` i `users.parquet` nie są zamrożone.
2. **Dodatkowy complete-case (94 295 → 92 754)** przeczy prereg §3 („no additional exclusions"). Do opisania w data statement.
3. **Liczby odbiegają od promptu strumienia:** 7 715 par i 482 matche (graf) vs 7 790 i 487 (prompt). OQ2 i OQ4 w `open-questions.md` mają niepewne wyjaśnienia (OQ4 to spekulacja).
4. **Siatka hiperparametrów w trzech wersjach** (prereg §6: tabela daje 12 konfiguracji, wiersz „Grid" 8, addendum i OQ9 6). Nie wiadomo, co uruchomiono. Trening skrócony do 100 epok (z 300), MPS, limit 2 h. Zapisano to jako addendum przed uruchomieniem M2–M4. OQ5/OQ6 dopuszczają własny SAGE i CPU dla LightGCN, więc urządzenie i implementacja nie są jednoznaczne.
5. `test_permutation_baseline_near_log2`: naiwny logLoss przy 20,7% pozytywów to 0,510, nie log 2 = 0,693. Nie wiadomo, na czym test działa i czy obejmuje M2–M4.
6. Prereg nie opisuje procedury „najlepszy z M2–M4 wybrany w foldach treningowych". Notebook (a) wpisuje M3 na sztywno.
7. Formalność: autor/recenzent w `ai-disclosure.md` to Jakub Smolarczyk. Logi sesji agentów (Antigravity/agy) powinny być zachowane, bo służą do oceny wkładu.

---

## 3. Badanie (a): czy struktura grafu niesie informację ponad propensje węzłów

### 3.1 Co to znaczy

- **Propensja nadawcy:** stała skłonność do swipe'owania w prawo, niezależnie od pary. **Propensja odbiorcy:** stała skłonność profilu do otrzymywania prawych swipe'ów. W modelu to przesunięcia na skali logitowej. Z H3a: wariancja efektu nadawcy ≈ 7,8, odbiorcy ≈ 0,56 (wartości z innego strumienia, nie z załączników grafowych).
- **Drabina modeli (prereg §5), wszystkie przewidują `y_right`:**

| Model | Logit | Intuicja |
|---|---|---|
| M0 | b + w·x | tylko cechy pary |
| M1 | b + a_s + c_r + w·x (L2) | + hojność nadawcy i popularność odbiorcy |
| M2 | M1 + u_s·v_r | + interakcja nadawca×odbiorca (wektory ukryte, wymiar 8–32) |
| M3 | jak M2, ale wektory z propagacji LightGCN (osobno po relacjach prawo/lewo) | gust wnioskowany z sąsiedztwa w grafie |
| M4 | GraphSAGE z cechami węzłów (inductive) | **wadliwy, patrz niżej** |

- **Dlaczego baseline to M1:** porównanie M2/M3 z M0 mierzyłoby głównie propensje. M1 je przejmuje, więc różnica M2/M3 − M1 mierzy tylko to, co zależy od konkretnej pary i nie wynika z cech pary ani ogólnych skłonności.
- **Protokoły:** P1 (transduktywny, krawędzie stratyfikowane po nadawcy, ewaluacja na krawędziach, gdzie oba węzły mają ≥ 5 krawędzi treningowych) jest nagłówkowy. P2 (zimny start, GroupKFold po nadawcy) ma być raportowany obok.

### 3.2 Wyniki (nb (a) §2, P1; bez CI)

| Model | logLoss | AUC | Lift@20% |
|---|---|---|---|
| Naiwny (baseline) | 0,5101 | – | – |
| M0 | 0,4987 | 0,5982 | 1,373 |
| M1 | 0,3160 | 0,9029 | 1,810 |
| M2 | 0,2801 | 0,9180 | 1,876 |
| M3 | 0,2765 | 0,9198 | 1,978 |
| M4 | 0,3160 | 0,9029 | 1,810 |

Różnice logLoss: naiwny → M0 −0,0114; **M0 → M1 −0,1827**; M1 → M2 −0,0359; M2 → M3 −0,0036; **M3 − M1 = −0,0395** (≈ 20× próg −0,002, estymata punktowa).

### 3.3 Interpretacja

- Przewidywalność `y_right` siedzi prawie w całości w propensjach węzłów, czyli w tym, *kto* swipe'uje i *kogo* oglądają. Cechy pary dają niewiele. Spójne z wariancją nadawcy ≈ 7,8 (H3a) i z M0 AUC ≈ 0,6 (H1: 0,58–0,64).
- Ponad propensje faktoryzacja obniża logLoss o ok. 0,036; LightGCN dokłada tylko ok. 0,004.
- AUC 0,90 pochodzi z P1: krawędzie nadawcy są rozdzielone między foldy, więc model zna jego propensję z innych swipe'ów. Przy zimnym starcie spodziewane AUC ≈ 0,6, ale **P2 nie jest zaraportowany**.

### 3.4 Uwagi i zagrożenia

1. **M4 ≡ M1** (identyczne do 4 miejsc: 0,3160 / 0,9029 / 1,810). To bug lub fallback, nie wynik. Nie pisać o GNN z cechami; drabina to faktycznie M0–M3.
2. **Brak CI, brak P2, brak zmienności ziaren.** Kryterium prereg (CI bez zera) nie zostało zweryfikowane. (a) jest wynikiem wstępnym.
3. **M1 to zły baseline dla „struktury".** M2 uczy interakcji nadawca×odbiorca, które mogą wynikać z interakcji cech profilu (np. płeć nadawcy × wiek odbiorcy), a M1 ma tylko różnice par i efekty addytywne. Trzecia możliwość to odtworzenie feedu (G1). Wynik nie odróżnia tych trzech źródeł.
4. **AUC 0,90 nie może być nagłówkowe** (P1, znani nadawcy).
5. Ewaluacja P1 pomija węzły z < 5 krawędziami treningowymi; odsetek wykluczonych nie jest znany. Wniosek dotyczy węzłów gęsto obserwowanych.
6. Skrócony trening działa przeciw M2–M4, więc dodatnia różnica nie jest nim zawyżona. Nie wiadomo, ile dołożyłby pełny trening.
7. Kalibracja: tylko rysunki M0 i M1 (nie widziałem), dla P1.
8. Próg −0,002 nie jest uzasadniony względem MDE.

### 3.5 Bezpieczne sformułowanie

> „W protokole P1 modele ze znanymi propensjami nadawców i odbiorców obniżają logLoss z 0,499 (cechy pary) do 0,316; faktoryzacja obniża go dalej o ok. 0,036 (estymata punktowa, bez CI i bez P2). Nie rozstrzygamy, czy to struktura gustów, interakcje cech profilu czy odtworzenie mechanizmu feedu."

---

## 4. Badanie (b): wzajemność ponad propensje

### 4.1 Co to znaczy

- **Uniwersum:** wszystkie 7 715 nieuporządkowanych par z zapisanymi swipe'ami **obu** stron, niezależnie od wyniku. To nie są pary zmatchowane (selekcja po wyniku byłaby błędem).
- **Obserwowany match** = `y_right(A→B) AND y_right(B→A)` (rekonstrukcja z krawędzi, bez kolumny `match`, OQ3). Wynik: 482.
- **Oczekiwany match** = Σ p̂_AB · p̂_BA po parach, gdzie p̂ pochodzi z M1 w cross-fittingu. Foldy są definiowane po parze {A,B}, więc oba p̂ pochodzą z modeli, które nie widziały żadnej z dwóch etykiet (test `pair_fold_no_leakage`).
- M1 jest modelem zerowym, więc nadwyżka mierzy **zależność decyzji A i B w parze ponad propensje i cechy pary**.

### 4.2 Wyniki (nb (b) §1)

- Obserwowane: **482**; oczekiwane: **341,8**; stosunek **1,410**; node bootstrap 95% CI **[1,268; 1,544]**.
- W jednostkach bezwzględnych: oczekiwane ≈ 4,4% par, obserwowane ≈ 6,2%; nadwyżka ≈ 140 matchy, ok. 1,8 p.p. na parę (wyliczone z 341,8/7 715 i 482/7 715).
- Jest też wykres obserwowane vs oczekiwane po 5 koszykach szansy (nie widziałem).

### 4.3 Interpretacja

Decyzje A i B są w tej parze dodatnio zależne ponad M1. Źródło tej zależności jest nierozstrzygnięte. Cztery zgodne wyjaśnienia:

| Wyjaśnienie | Mechanizm | Rozróżnione? |
|---|---|---|
| Wspólny gust | A i B pasują w sposób nieobecny w cechach i propensjach | Nie |
| Feed (G1) | B zobaczył A, bo A go polubił (np. kolejka „kto cię polubił") | Nie |
| Kalibracja p̂ | M1 zaniża p̂ w tym uniwersum | Nie sprawdzono |
| Selekcja par | obustronna ekspozycja nielosowa; 246 matchy z jednym swipe'em wykluczone (G15) | Nie |

### 4.4 Uwagi i zagrożenia

1. **Kalibracja to najsłabszy punkt.** Nadwyżka znika przy zaniżeniu p̂ o ok. 19% w każdym kierunku (√1,41 ≈ 1,19). Brak porównania Σp̂ z faktycznymi prawymi swipe'ami w uniwersum (osobno A→B i B→A).
2. **Feed (G1):** jeśli ekspozycja B na A zależy od lajka A, nadwyżka to mechanizm aplikacji.
3. **Wrażliwość na 246 par z jednym swipe'em** to tylko zdanie w notebooku, bez liczby.
4. **Tylko M1.** Brak p̂ z M2/M3; gdyby struktura niosła informację, część nadwyżki powinna zniknąć (spójność z (a)). Jeśli nadwyżka nie zmieni się, rośnie waga wyjaśnień feedowych i kalibracyjnych.
5. Nie wiadomo, czy node bootstrap ponownie dopasowuje modele. Jeśli nie, CI jest zbyt wąskie.
6. Brak kryterium w prereg, więc wynik eksploracyjny. 482 matche różnią się od 487 z H1.

### 4.5 Bezpieczne sformułowanie

> „W parach z obustronną decyzją (n = 7 715) zaobserwowano 482 matche wobec ok. 342 oczekiwanych przy niezależności decyzji, warunkowo na propensjach i cechach pary (stosunek 1,41, node bootstrap CI 1,27–1,54). Wynik eksploracyjny, zgodny ze wspólnym gustem, mechanizmem feedu i zaniżeniem p̂; tych wyjaśnień nie odróżniamy."

Nie pisać: „wzajemność", „dopasowanie", „gust" jako wniosek; że CI obejmuje niepewność p̂.

---

## 5. Badanie (c): hierarchia pożądania („ligi")

### 5.1 Co to znaczy

- **D(u):** cross-fitted efekt odbiorcy z M1, przeliczony na percentyl (0–100%) wśród odbiorców. Sklasyfikowano 1 354 odbiorców; średni percentyl 50,0% wynika z konstrukcji.
- Różnica rang = percentyl odbiorcy minus percentyl nadawcy (kosze ≥ 100 par). Dwie krzywe: (1) P(prawy swipe | różnica D) po krawędziach; (2) P(B→A prawo | A→B prawo, D(B) − D(A)) w parach z obustronną decyzją („aspiration gap").
- Nieznane: jak potraktowano nadawców bez węzła odbiorcy (1 525 nadawców vs 1 354 odbiorców).

### 5.2 Wyniki (tylko markdown notebooka)

- Krzywa 1: wyższe D dostaje więcej prawych swipe'ów („silna hierarchia akceptacji").
- Krzywa 2: wzajemność warunkowa płaska, ok. 28%, bez spadku z różnicą lig.
- **Brak w outputach:** liczb, CI, statystyki trendu, modelu z interakcją, MDE. Wykresów nie widziałem.

### 5.3 Interpretacja i uwagi

1. **Krzywa 1 jest w dużej mierze tautologią** (D to efekt odbiorcy z prawych swipe'ów). Cross-fitting czyni z niej test stabilności, nie dowód lig. Właściwy test Brucha i Newmana to zależność od *różnicy* ponad efekty główne, czyli krzywa 2.
2. **Błąd pomiaru w D:** efekt odbiorcy jest szacowany z ograniczonej liczby swipe'ów i skurczony przez L2 (wariancja odbiorcy ≈ 0,56 jest mała). Zaszumione percentyle spłaszczają nachylenie, więc płaska krzywa 2 może częściowo wynikać z szumu.
3. **Płeć:** percentyle liczone łącznie mieszają się z płcią (H2: F→M ≈ 8,5%, M→F ≈ 29,6%). Płaskie ~28% może maskować różne trendy w warstwach.
4. **Selekcja:** krzywa 2 jest warunkowana na A→B prawo i obustronnej ekspozycji (G1, G15).
5. **Moc:** bez MDE wolno pisać „nie widzimy spadku", nie „nie ma spadku".
6. **Literatura:** Bruch i Newman analizowali wiadomości (kosztowny sygnał), nie swipe'y (tani). Nie twierdzić replikacji ani obalenia; „zgodne z / odmienne od" z zastrzeżeniem różnicy danych.

### 5.4 Bezpieczne sformułowanie

> „W parach z obustronną decyzją nie widzimy spadku wzajemności z różnicą pożądania (ok. 28% w całym zakresie, wg wykresu). Wynik eksploracyjny i opisowy, bez oszacowania mocy: nie wykluczamy małego efektu. Dane to swipe'y, nie wiadomości, więc wynik nie jest replikacją Brucha i Newmana."

Zdanie o „silnej hierarchii akceptacji" nie powinno wejść do preprintu jako wynik.

---

## 6. Zaplanowane, ale niewidoczne w wynikach

- P2 (zimny start) i zmienność ziaren
- CI dla Δ(a) (bootstrap po nadawcach i odbiorcach)
- Symulacja mocy Z5 i MDE struktury
- Ablacja cech deklarowanych (wiek / zainteresowania / styl życia) i MDE stylu życia
- Kalibracja p̂ i wrażliwość na 246 par dla (b)
- Poprawny M4

W preprincie wymienić je jako ograniczenia lub pracę niewykonaną, bez sugerowania, że istnieją. Zespół nie ma czasu na dodatkowe badania.

---

## 7. Co trafia do preprintu

| Prio | Wynik | Rola | Pewność |
|---|---|---|---|
| 1 | Propensje węzłów dominują (0,4987 → 0,3160; naiwny 0,5101) | **Wynik główny** | Najwyższa |
| 2 | Faktoryzacja ponad M1 (≈ −0,036; LightGCN ≈ −0,004) | Wstępny, jawny brak CI i P2 | Niska do średniej |
| 3 | Nadwyżka matchy (482 vs 341,8; 1,41) | Eksploracyjny, z czterema wyjaśnieniami | Niska do średniej |
| 4 | Płaska wzajemność wobec różnicy pożądania | Jedno zdanie lub aneks | Niska |
| – | M4, krzywa 1 jako dowód lig, „silna hierarchia", AUC 0,90 jako nagłówek | **Nie wchodzi** | – |

Punkt 1 jest najmocniejszy, bo różnica 0,18 jest wielokrotnie większa niż cokolwiek innego i nie zależy od brakujących CI.

**Obowiązkowe ograniczenia:**

1. M4 wycofany (≡ M1); wyniki dotyczą M0–M3.
2. Brak CI i P2 dla (a); kryterium prereg niezweryfikowane.
3. Skrócony trening (100 epok, mniejsza siatka, MPS).
4. Dodatkowy complete-case (92 754) i różnice liczb względem H1; wersja danych względem v1 do potwierdzenia.
5. G1/G3/G15: zachowanie uwarunkowane ekspozycją i feedem, brak czasu w obrębie dnia, 246 matchy z jednym swipe'em, match ≠ najem, wąska próba (65% profili 18–20).
6. (b) i (c) bez kryteriów w prereg, więc eksploracyjne; analizy dodane później oznaczyć jako `post hoc` z datą.

---

## 8. Wykresy

| # | Wykres | Typ | Gdzie | „Czego NIE znaczy" |
|---|---|---|---|---|
| 1 | Drabina modeli (a) | dot plot logLoss (naiwny, M0–M3) z linią odniesienia; bez M4; CI jeśli się uda | preprint + plakat | nie znamy gustów; 0,90 AUC to nie ogólna trafność |
| 2 | Obserwowane vs oczekiwane matche (b) | dwa słupki (≈ 4,4% vs ≈ 6,2% par) lub koszyki z przekątną „niezależność" | preprint + plakat | nie dowodzi wspólnego gustu |
| 3 | Kalibracja M0 vs M1 (reliability diagram) | przewidziane vs obserwowane | preprint/aneks | brak wersji dla uniwersum (b) = ograniczenie |
| 4 | Lift@20% | słupki z linią 1,0 (M1 1,81×, M3 1,98×) | plakat | to P1, nie przewidywanie dla nowego użytkownika |
| 5 | Wzajemność vs różnica lig (c) | linia z przedziałami w koszach, linia średniej | aneks / małe pole | płaska linia ≠ brak efektu |

Pominąć: krzywą 1 (c) i mapy UMAP/t-SNE (brak testu stabilności). Wykresy 5 i krzywa 1 wyglądają efektownie, a niosą najmniej; wartość leży w wykresach 1 i 2. Na plakacie jedno zdanie łączące: pierwszy wynik jest mocny, drugi to hipoteza o źródle zależności.

---

## 9. Narracja na 30 sekund

> „Sprawdziliśmy, czy w sieci swipe'ów jest coś więcej niż sama hojność nadawców i popularność odbiorców. Głównie liczy się to, *kto* swipe'uje i *kogo* się pokazuje; cechy pary dodają niewiele. Modele z ukrytymi czynnikami poprawiają przewidywania o ok. 0,04 logLoss, ale nie umiemy powiedzieć, czy to struktura gustów, interakcje cech czy mechanizm feedu. W parach z obustronną decyzją mamy o 41% więcej matchy, niż wynika z niezależnych propensji, ale to zależy od kalibracji i od tego, jak aplikacja pokazuje profile. Hierarchii »lig« we wzajemności nie widzimy, ale nie mamy mocy, by wykluczyć mały efekt. Wszystkie wyniki dotyczą zachowania w aplikacji, nie preferencji ani najmu."

---

## 10. Przewidywane zarzuty (red teaming) i obrona

| Zarzut | Zasadność | Najlepsza obrona | Czego brakuje |
|---|---|---|---|
| M4 ≡ M1 | Wysoka | Jawnie wycofany, wnioski tylko o M0–M3 | Diagnoza buga |
| Brak CI i P2 dla (a) | Wysoka | Oznaczone jako wynik wstępny; Δ ≈ 20× próg; główny wynik (propensje) nie zależy od CI | Bootstrap CI, P2 |
| Brak kalibracji p̂ w (b) | Wysoka | Wynik eksploracyjny, wymienione cztery wyjaśnienia | Σp̂ vs obserwowane w uniwersum |
| M1 nie jest baselinem dla „struktury" (interakcje cech, feed) | Wysoka | Sformułowanie nie przypisuje wzrostu strukturze | Baseline z interakcjami cech |
| Dane ≠ v1; dodatkowy complete-case | Średnia do wysokiej | Opis w data statement | SHA parquetu vs v1 |
| Wnioski (c) bez liczb i mocy | Średnia | Tylko jedno zdanie „nie widzimy", bez replikacji | MDE, warstwy płci |

Ewentualna waga > 1: niepotwierdzona wersja danych (jeśli SHA się nie zgodzi, porównania z H1/H2/H3a tracą sens).

---

## 11. Otwarte pytania do rozstrzygnięcia w sesji agregującej

1. Czy SHA parquetu użytego w grafie zgadza się z `docs/data-contract-v1.md`? (Najtańsze, ok. 30 min, a decyduje o spójności z resztą projektu.)
2. Czy OOF jest zapisane na dysku? Jeśli tak, bootstrap CI dla Δ(a) to ok. 1 h i najtaniej zmienia „wynik wstępny" w wynik z niepewnością.
3. Czy M4 wyłączyć i opisać, czy naprawić? (Przy braku czasu: wyłączyć.)
4. Spójność z H1/H2/H3a: M0 AUC w grafie (P1) vs 0,58–0,64 (P2 w H1) to różne protokoły, więc nie porównywać bez zaznaczenia.
5. Jak w preprincie połączyć wynik główny (propensje) z H3a (wariancja nadawcy ≈ 7,8)? To ta sama obserwacja z dwóch stron.

## 12. Minimalny prompt dla Claude Code (jeśli będzie czas)

```
Gałąź: fix/graph-audit (z main). Commity tylko po zgodzie. uv run --frozen, nigdy --active, bez pkill, bez bio/user_key, wyniki wyłącznie agregaty (komórki ≥ 5).
1. Wypisz SHA-256 plików h1_analysis_dataset*.parquet i porównaj z docs/data-contract-v1.md; podaj liczby wierszy i lejek; wyjaśnij 94 295 → 92 754.
2. Ustal, dlaczego M4 ≡ M1; napraw albo jawnie wyłącz M4 w kodzie i raporcie.
3. Z zapisanych predykcji OOF: ΔlogLoss (M2/M3 vs M1) z bootstrapem po nadawcach i po odbiorcach (1000, szerszy CI), dla P1 i P2; odsetek krawędzi wykluczonych w P1; konfiguracje faktycznie uruchomione.
4. (b): Σp̂ vs zaobserwowane prawe swipe'y w uniwersum (A→B i B→A osobno); ratio obs/exp z p̂ z M1, M2, M3.
Akceptacja: liczby w numbers.json i wydrukowane agregatami; tests/graph zielone; zmiany względem prereg wpisane jako "post hoc" z datą.
```
