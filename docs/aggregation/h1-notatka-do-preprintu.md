# Notatka H1 (RentFriends, kurs AMC): badania, wyniki, interpretacja, uwagi

## 1. Metadane

- **Wersja notatki:** 1.0, data 2026-11-10. Autor: Claude (przewodnik po H1) dla Dominika (lead badawczy).
- **Wersja danych:** v1 (decyzje końcowe po walidacji tagów), SHA-256 `fdbc9d3ec8b86b8e…`. Poprzednia wersja v0 (mapowanie tagów agenta): `7d15f84be3d173c8…`. Przy każdej liczbie podaję wersję; bez oznaczenia = v1.
- **Źródła (czytelnik ich nie widzi):** notebook `h1-hypothesis-rendered`, `h1-summary.md`, `rebase-v1-2026-11-09.md`, `audit-fixes-2026-11-08.md`, `open-questions.md`, `d15-conflict-investigation.md`, `data-contract-v1.md`, `tag-validation/decisions.md`, `tag-validation/impact.md`, prompt początkowy, zasady AMC.
- **Nie miałem:** `rentfriends_hipotezy_karta_eksploracji.md`. Oznaczenia G1–G18, D1–D19, Q1–Q18, O1–O13 przyjmuję tak, jak cytują je źródła.
- **Zasady tej notatki:** liczby tylko ze źródeł. Oceny własne oznaczam jako „(ocena)”. Brak danych wierszowych, `bio` i `user_key`.
- **Słowniczek:** ΔLL to wzrost log-wiarygodności modelu po dodaniu bloku zmiennych. Jest to miara dopasowania, a nie „procent wyjaśnionego”. Zakłada niezależne swipe'y i dlatego zawyża siłę dowodu. OR to iloraz szans. Bootstrap klastrowy losuje całych użytkowników. AUC i AUC-PR to miary rozróżniania prawych i lewych swipe'ów.

## 2. Cel i werdykt H1

**H1:** zgodność stylu życia przewiduje prawy swipe silniej niż zgodność wieku i zainteresowań. Jednostką jest skierowany swipe A→B na profil, a wynikiem `y_right`.

**Kryterium z karty M1:** przyrost dopasowania po dodaniu stylu życia ma być większy niż po dodaniu wieku i zainteresowań, a CI różnicy nie może obejmować zera.

**Werdykt (v1): H1 niepotwierdzona.** Kryterium jest spełnione w kierunku przeciwnym: styl życia minus wiek+zainteresowania = −524,1 [−905,6; −323,4] (ΔLL, blok ostatni; v0: −504,5 [−883,4; −300,8]).

**Streszczenie:**
1. Prawy swipe przewiduje przede wszystkim wiek odbiorcy względem nadawcy, jako kara za starszego odbiorcę, oraz para płci. Udział wieku w sumie przyrostów ΔLL wynosi 90,6% [70,8; 96,0].
2. Styl życia i zainteresowania dodają niewiele (razem 9,4% [4,0; 29,2]), a poza próbą styl życia po uwzględnieniu wieku nie poprawia predykcji.
3. Co wnosi więcej, styl życia czy zainteresowania, jest nierozstrzygnięte i zależy od klasyfikacji tagów.

**Nagłówek roboczy:** *demografia wygrywa, deklarowane dopasowanie dodaje niewiele.* „Demografia” = wiek plus kontrole płci i miasta. „Deklarowane dopasowanie” = styl życia i zainteresowania.

## 3. Dane, próba, specyfikacja

- **Lejek:** 116 414 swipe'ów, potem 95 144 na profile (−21 270 na ogłoszenia), 94 295 bez Hyderabadu, 93 717 ze znanym wiekiem obu stron (próba H2/H3a), 92 754 z co najmniej jednym wspólnie znanym polem stylu życia (**próba H1**, 1525 nadawców, 1354 odbiorców, 20,7% prawych). Liczba 93 330 z wcześniejszej wersji była błędem lejka. Próba jest ta sama w v0 i v1.
- **Cechy:** z wersji profilu z dnia swipe'a (D7). Tagi stylu życia uzupełniają braki pól strukturalnych (D12, D13).
- **Bloki po 3 zmienne:**
  - wiek: `same_band`, `age_band_diff_abs`, `age_band_diff` (kierunek: odbiorca minus nadawca);
  - zainteresowania: Jaccard, liczba wspólnych, różnica liczby tagów;
  - styl życia: odsetek zgodnych pól, konflikt tagów, liczba wspólnych tagów.
- **Kontrole w każdym modelu:** 8 zmiennych pary płci (nadawca→odbiorca) i miasto.
- **Estymator:** regresja logistyczna (pooled logit) z SE klastrowanymi dwustronnie. Nie użyto modelu z efektami losowymi (O3).
- **CI:** bootstrap klastrowy, B = 1000, ziarno 42, osobno po nadawcach i po odbiorcach. Konserwatywnie bierzemy szerszy przedział. CV: 5 foldów po nadawcach. Test tasowania: 500 permutacji.
- **Skala efektu kontroli:** pseudo-R² modelu z samymi kontrolami 0,038, a pełnego 0,0505. AUC poza próbą: same kontrole 0,605, plus wiek 0,638, plus styl życia 0,615, plus zainteresowania 0,612.

## 4. Rejestr badań

Skróty statusu: K = konfirmacyjne, PW = pre-rejestrowana wrażliwość, PH-A = post hoc (audyt), PH-T = post hoc (walidacja tagów), E = eksploracyjne. Miejsce: T = tekst główny, A = appendix, P = plakat.

| ID | Nazwa | Cel | Metoda | Kluczowy wynik | Interpretacja | Status | Siła | Główne zastrzeżenie | Źródło | Miejsce |
|---|---|---|---|---|---|---|---|---|---|---|
| H1-01 | Próba i lejek | Wyjaśnić 92 754 vs 93 717 vs 93 330 | Jeden lejek | 116 414 → 92 754; 93 330 to błąd | Próba H1 = H2/H3a minus 963 swipe'y bez pola stylu życia | opisowe | silna | 963 wypada z modelu (O4) | notebook §2; audyt Z8b | A |
| H1-02 | Odtworzenie v0 | Sprawdzić, że kod odtwarza stare liczby | `spec_old`, asercje | 41,38 / 739,14; zgodność do ≤ 0,0036 (zaokrąglenia) | Brak rozbieżności | kontrola odtwarzalności | silna | tolerancja 1e-3 niemożliwa przy 2 miejscach (Q16) | notebook §6.1; rebase §0 | pominąć (1 zdanie w A) |
| H1-03 | Stawki prawych swipe'ów wg grup | Surowy obraz bez kontroli | Stawki z CI po nadawcach | konflikt 20,4% vs brak 20,7%; zgodność wysoka 21,7%, niska 20,2%; Jaccard wysoki 21,7% vs 20,2%; to samo pasmo 21,3% vs 19,8%; „brak danych” 12,1% (n = 965) | Różnice małe, CI zachodzą | E | słaba | brak kontroli, CI zachodzą | notebook §3 | A (ew. P jako wstęp) |
| H1-04 | Model główny i kontrole | Te same kontrole we wszystkich modelach; para płci zamiast `same_sex` | Pooled logit, `sex_pair` | OR F→M 0,42 [0,32; 0,53], M→F 1,65 [1,25; 2,20]; ΔLL(wiek+zainteresowania) 731 → 406 po wprowadzeniu `sex_pair` (v0, audyt) | Płeć pary jest silną kontrolą i zmienia rozmiar bloku wieku | PH-A | umiarkowana | wynik zależy od kontroli; zmiana po wynikach | notebook §6.2; audyt Z1–Z2 | A (para płci łączy się z H2) |
| H1-05 | Wiek: kierunek | Czy `age_band_diff` to „podobny wiek”, czy kierunek | Logit z FE pasma nadawcy | młodszy o 1: OR 0,97 [0,87; 1,09]; starszy o 1: 0,62 [0,57; 0,68]; starszy o 2+: 0,35 [0,29; 0,43]; zgodność pasma 0,78 [0,56; 1,07] | Kara za starszego odbiorcę, brak premii za młodszego | PH-A | silna (opis), słaba (mechanizm) | G1, 4 grube pasma, 65% profili to 18–20 | notebook §4; audyt Z3 | T, P |
| H1-06 | Zainteresowania | Czy wspólne hobby u prawych swipe'ów > przypadek | Jaccard, IDF-Jaccard, permutacja, sufit 9 tagów | prawe − lewe 0,0049 [−0,0011; 0,0108]; IDF 0,0042 [−0,0009; 0,0094] | CI obejmuje 0: brak wykrytej różnicy | PW (sufit PH-A) | umiarkowana | 82,9% swipe'ów ma surowo 9 tagów; p permutacji optymistyczne | notebook §5; audyt Z6 | A |
| H1-07 | Trzy bloki: pierwszy, ostatni, średnia po 6 kolejnościach | Ile wnosi każdy blok niezależnie od kolejności | ΔLL, ΔLL/df, ΔAIC | średnia: wiek 533,8, styl życia 32,6, zainteresowania 23,1; ΔLL/df 177,9 / 10,9 / 7,7; ΔAIC średnie −1061,5 / −59,2 / −40,2 | Wiek dominuje, każdy blok „opłaca się” wg AIC | E / PH-A | umiarkowana | naiwne ΔLL, bez klastrowania | notebook §6.3; audyt Z4 | T (w karcie H1-08) |
| H1-08 | **Kryterium główne**: CI różnicy przyrostów | Formalny test H1 | Bootstrap po nadawcach i odbiorcach, 3 definicje przyrostu | styl życia − wiek+zainteresowania −524,1 [−905,6; −323,4]; − wiek −499,2 [−855,9; −276,8]; − zainteresowania +7,3 [−81,4; 83,0] | H1 niepotwierdzona; styl życia vs zainteresowania nierozstrzygnięte | K | silna (kierunek) | nierówna rozdzielczość pomiaru; G1 | notebook §6.4; audyt Z5 | T, P |
| H1-09 | CI przyrostów, stosunek S/Z, udział wieku | Przedziały dla samych przyrostów | Percentyle bootstrapu | udział: wiek 90,6% [70,8; 96,0], zainteresowania 3,9% [0,6; 19,2], styl życia 5,5% [1,4; 17,3]; stosunek S/Z 1,41 [0,18; 13,18] | Wiek ≈ 90%; S/Z nieokreślone | PH-T | umiarkowana | percentylowe CI nieujemnego ΔLL jest obciążone (Q15) | notebook §6.4b | T (udział), A (CI) |
| H1-10 | Tasowanie stylu życia | Czy sygnał stylu życia > przypadek | Tasowanie całych odbiorców, 500 permutacji | 30,3 vs 5,1 [0,4; 14,7] (v0: 40,5 vs 5,1 [0,4; 15,6]) | Mały sygnał ponad przypadek | K | umiarkowana | p = minimum 1/501, brak klastrowania po nadawcach (ocena) | notebook §6.5 | T |
| H1-11 | CV po nadawcach | Czy styl życia pomaga u nowych osób | 5 foldów, logloss, AUC, AUC-PR, sparowane różnice | styl życia − wiek+zainteresowania: AUC −0,0245 [−0,0353; −0,0133]; styl życia jako ostatni: AUC +0,0007 [−0,0015; 0,0030]; jako pierwszy: +0,0099 [0,0036; 0,0164] | Mały zysk ponad kontrole, zero po wieku | K | umiarkowana | 1 podział CV; CI warunkowe na modelach foldów | notebook §9; audyt Z5 | T, P |
| H1-12 | Styl życia per pole | Które pola niosą sygnał | Wald klastrowy, Holm na 7, kierunek palenia | min. p Holma 0,56 (`cleanliness`); niepalący → użytkownik OR 0,86 [0,78; 0,95], symetria p = 0,66 | Żadne pole nie wyróżnia się po korekcie | E | słaba | 74–81% braków; Holm tylko na 7 testów | notebook §7; audyt Z7 | A |
| H1-13 | 12 scenariuszy wrażliwości z CI | Czy wniosek zależy od próby i specyfikacji | 12 wariantów, CI różnicy | ΔLL styl życia 22,1–54,1; ΔLL wiek+zainteresowania 357–901; różnica ujemna, CI bez zera w 12/12 | Wniosek odporny | 8 PW, 4 PH-A | silna | brak scenariusza z Hyderabadem (O12) | notebook §8, §8b | A (1 zdanie w T) |
| H1-14 | Konflikt D15 (52%) | Czy 52% to błąd | Permutacja tagów odbiorców, 200 powtórzeń | 52,41% vs 52,51% [52,27; 52,73] przy niezależności (v0: 52,32% vs 52,39%) | Prawdziwa prewalencja, zmienna nie różni się od losowej | PH-T | silna | grupa palenia dubluje pole `smoking` (Q13) | notebook §9c; D15 | A |
| H1-15 | Walidacja tagów A i B | Zgodność agenta z człowiekiem | 1 recenzent, 1 runda, reguły zamrożone | A: 96,1%, κ 0,960 [0,928; 0,984]; B (Claude): 86,8%, κ 0,756 [0,632; 0,868], ważona 92,3% | Mapowanie wiarygodne; granica hobby/styl życia słabo zgodna | walidacja instrumentu | A silna, B słaba do umiarkowanej | jeden recenzent, nie w pełni ślepy, bez testu powtórnego | `decisions.md`; notebook §10 | T (krótko), A |
| H1-16 | Kontrakt v1 | Zamrozić v1 z decyzji walidacji | Konsensus A + B + scalenia | zmieniony zbiór zainteresowań 56,6% swipe'ów; status pól stylu życia 0,0%; konflikt D15 0,09% | v1 różni się od v0 tylko kolumnami pochodnymi od tagów | infrastruktura, PH-T | silna | decyzja zespołu o v1 | `data-contract-v1.md` | A |
| H1-17 | Wrażliwość na słownik | Czy styl życia vs zainteresowania zależy od klasyfikacji | 5 wariantów, wspólne losowania | S/Z: 3,05 [0,27; 26,03] (v0) → 1,71 (A+B) → 1,41 [0,18; 13,18] (v1); udział wieku 89,3–90,6% | S vs Z nierozstrzygnięte; wiek odporny | PH-T | umiarkowana | jeden recenzent; po obejrzeniu wyników | notebook §9b; `impact.md` | T (krótko), A |
| H1-18 | Dekompozycja po tagach | Który tag przesuwa wynik | Jeden refit na decyzję | `cooking` zainteresowania +7,81 / styl życia −3,81; scalenia razem −0,41 / −8,41; cały v1 − v0: +9,16 / −9,92 | Największy spadek stylu życia dają scalenia, a nie sama granica | PH-T | słaba | punktowo, bez CI; mechanizm nieznany | rebase Z4; `impact.md` | A |
| H1-19 | AUC jako blok pierwszy: S vs Z | Jedyny wynik pro-styl-życia z v0 | CV, sparowane różnice | v0: +0,0075 [0,0017; 0,0137]; v1: +0,0032 [−0,0033; 0,0093] | Nie przetrwał zmiany klasyfikacji | PH-T | słaba | wynik zależny od słownika | rebase Z4 | A (w T jako przykład nieodporności) |

## 5. Karty skrócone (badania rekomendowane do tekstu głównego lub plakatu)

**H1-08 (z H1-07 i H1-09). Kryterium główne.** Test H1 według karty M1: różnica przyrostów ΔLL z bootstrapem klastrowym po nadawcach i odbiorcach. Wyszło −524,1 [−905,6; −323,4], a wiek ma 90,6% sumy przyrostów. Wynik jest taki sam dla trzech definicji przyrostu, 5 słowników i 12 scenariuszy. Zastrzeżenie: wiek jest kompletny, a pola stylu życia mają 47–92% braków na poziomie par, więc porównanie miesza siłę związku z jakością pomiaru. Wolno napisać, że w tym pomiarze deklarowane dopasowanie dodaje niewiele. Nie wolno napisać, że styl życia nie ma znaczenia.

**H1-05. Wiek jako kierunek.** Starszy o jedną grupę: OR 0,62 [0,57; 0,68], starszy o 2+: 0,35 [0,29; 0,43]. Młodszy o 1 grupę: 0,97 [0,87; 1,09], czyli bez premii. Dla nadawców 18–20 stawka prawych spada od 20,5% (to samo pasmo) do 6,6% (starszy o 3). Wiek nie zależy od słownika tagów. Zastrzeżenia: G1 (feed), grube pasma, mechanizm nieznany. Analiza jest post hoc (audyt), ale znak i wielkość są silne. Najlepszy kandydat na wynik „wizytówkowy”.

**H1-11. Walidacja poza próbą.** Styl życia jako ostatni blok nie poprawia predykcji (AUC +0,0007 [−0,0015; 0,0030]), a ponad same kontrole daje +0,0099 [0,0036; 0,0164]. Wiek jako ostatni blok daje +0,0231 [0,0130; 0,0330]. Ogólne AUC modeli to około 0,6, więc moc predykcyjna wszystkich bloków jest mała. Uwaga: nagłówek 4.3 w `h1-summary.md` („bez zysku poza próbą”) jest prawdziwy tylko dla bloku ostatniego i trzeba go doprecyzować.

**H1-10. Tasowanie stylu życia.** Przyrost 30,3 wobec 5,1 [0,4; 14,7] przy tasowaniu całych odbiorców. Sygnał stylu życia jest więc większy niż przypadek, a po uwzględnieniu wieku, zainteresowań i poza próbą praktycznie nieużyteczny. Żadne z 7 pól nie przechodzi Holma (H1-12), więc sygnał jest rozproszony. P = 1/501 to dolna granica rozdzielczości testu i nie uwzględnia klastrowania po nadawcach (ocena).

**H1-17 (z H1-18 i H1-19). Słownik tagów.** Stosunek ΔLL stylu życia do zainteresowań spada z 3,05 do 1,41, ale przedziały obejmują 1 w każdym wariancie. AUC jako blok pierwszy (S vs Z) traci przewagę stylu życia (+0,0075 → +0,0032, CI obejmuje 0). Największy spadek ΔLL stylu życia (−8,41) dają scalenia tagów, a nie granica hobby/styl życia. To przykład poprawnie uzasadnionego wyniku negatywnego (nierozstrzygnięte) i zarazem miejsce, gdzie badacz ma stopnie swobody (jeden recenzent znający hipotezę).

**H1-15. Walidacja tagów.** Zadanie A: κ 0,960 [0,928; 0,984], mapowanie agenta zostaje. Zadanie B: κ 0,756 [0,632; 0,868] i zgodność ważona 92,3% przy regule ≥ 95%, więc reguła niespełniona i kategorie pochodzą z decyzji końcowych. Bez tagu `cooking` zgodność ważona wynosiłaby 95,6%. Referencją jest jeden recenzent (lead badawczy), nie w pełni ślepy; trzy z czterech zmian po przeglądzie przesuwają etykietę w stronę propozycji agenta. κ mierzy zgodność z zamierzeniem codebooka, a nie poprawność kategorii.

## 6. Rejestr twierdzeń

**(a) Wolno napisać (z zakresem i pewnością):**
- W danych aplikacji (prawy swipe, 92 754 swipe'ów, studencka próba, ekspozycja wyznaczona przez feed) wiek odbiorcy względem nadawcy przewiduje prawy swipe silniej niż zgodność stylu życia lub zainteresowań (−524,1 [−905,6; −323,4]); ten kierunek utrzymuje się w v0, v1, 5 słownikach i 12 scenariuszach.
- Odbiorca starszy od nadawcy o jedną grupę wiekową ma niższe szanse prawego swipe'a (OR 0,62 [0,57; 0,68]) niż odbiorca z tej samej grupy. Dla młodszego nie wykryto różnicy.
- Styl życia po uwzględnieniu wieku i zainteresowań nie daje wykrywalnej poprawy predykcji u nowych nadawców (AUC +0,0007 [−0,0015; 0,0030]). Ponad same kontrole daje małą poprawę (+0,0099 [0,0036; 0,0164]).
- Czy styl życia wnosi więcej niż zainteresowania, jest nierozstrzygnięte i zależy od klasyfikacji tagów (stosunek 1,41–3,05, przedziały obejmują 1).
- 52,4% swipe'ów ma konflikt tagów stylu życia, tyle samo co przy niezależności stron.
- Prawy swipe w aplikacji to nie decyzja o najmie.

**(b) Zdania zakazane:**
- „Ludzie wolą podobny wiek” i inne ujęcia „podobieństwa” wieku.
- „Styl życia nie wpływa na wybór współlokatora” lub „brak wpływu”. Moc nie była badana, więc nie podajemy też progu „nie wykrywamy efektu większego niż X”.
- Język przyczynowy („wiek powoduje odrzucenia”). Chodzi o korelacje uwarunkowane ekspozycją (G1).
- „Zainteresowania są najsłabsze” (zastąpione).
- „H1 obalona” (formalnie: niepotwierdzona, kryterium spełnione w kierunku przeciwnym).
- „AUC jako blok pierwszy świadczy o przewadze stylu życia nad zainteresowaniami”.
- „Zwalidowano z kilkoma adnotatorami” lub „κ potwierdza słownik” (jeden recenzent).
- Twierdzenia o zdjęciach lub przewijaniu (hipoteza niezweryfikowana, brak zdjęć w danych).

## 7. Wizualizacje dostępne w notebooku

Opis na podstawie kodu i podpisów; samych obrazów nie widziałem. Ocena czytelności jest moją oceną.

| Wykres | Pokazuje | Dla laika | Niepewność | Sekcja |
|---|---|---|---|---|
| Stawki prawych swipe'ów wg 4 grup | surowe stawki | wysoka | CI bootstrapu (wg tabel) | §3 |
| Permutacja Jaccarda | obserwowane vs losowe pary | średnia | rozkład permutacji | §5 |
| Przyrosty trzech bloków | ΔLL pierwszy/ostatni/średnia | średnia | brak w wykresie (CI w 6.4b) | §6.3 |
| **Wykres różnic przyrostów (forest)** | −524 vs +7 z CI | średnia | tak, CI konserwatywne | §6.4 |
| **Histogram tasowania stylu życia** | 30,3 vs rozkład zerowy | wysoka | rozkład zerowy | §6.5 |
| 12 scenariuszy wrażliwości | ΔLL w scenariuszach | niska | w wykresie brak (CI w §8b) | §8 |
| Wrażliwość na słownik (`dictionary_sensitivity.png`) | stosunek S/Z, skala logarytmiczna | niska | tak | §9b |

**Brak wykresu** dla wieku (§4 ma tylko tabele) i dla CV (tylko tabele). To luka, bo wiek jest najsilniejszym wynikiem. **Kandydaci na „bohatera” plakatu:** mapa stawek wg kierunku różnicy wieku (do zrobienia), forest plot różnic, histogram tasowania.

## 8. Wrażliwość i odporność

**Przetrwało:**
- Znak i istotność kryterium H1 w v0 i v1, w 5 słownikach i 12/12 scenariuszach (ΔLL styl życia 22,1–54,1; wiek+zainteresowania 357–901).
- Kolejność wiek > styl życia > zainteresowania w scenariuszach (i)–(vi); udział wieku 89,3–90,6%.
- Kierunek wieku (niezależny od słownika).
- Wyłączenie uzupełniania pól tagami (scenariusz (v) w `impact.md`): kolejność bez zmian, ale próba kurczy się do 92 247 i 74,9% swipe'ów zmienia status pola.

**Nie przetrwało lub zmieniło się:**
- „Zainteresowania są najsłabsze” (v0 3,05 → v1 1,41, CI obejmuje 1).
- AUC jako blok pierwszy, styl życia vs zainteresowania (+0,0075 → +0,0032, CI obejmuje 0).
- Zmiana ΔLL v1 − v0 jest istotna po losowaniu odbiorców, ale nie po losowaniu nadawców (konserwatywnie: nierozstrzygnięte).

**Niezbadane:** wrażliwość z Hyderabadem (O12), model z efektami losowymi (O3), powtarzane CV z wieloma ziarnami (O8), moc statystyczna. Scenariusze z zastępczym kodem pola `lifestyle` z `often_out` są założeniem, a nie danymi.

## 9. Ograniczenia i otwarte kwestie

- **G1:** ekspozycję wyznacza feed o nieznanym działaniu. Wyniki to zachowanie warunkowe na ekspozycji. 65% wyświetlanych profili to grupa 18–20 (G13). Próba jest wąska i studencka.
- **Rozdzielczość pomiaru (G14):** 5 z 7 pól stylu życia ma 74–81% braków na poziomie profili (47–92% na poziomie par). `cleanliness` i `noise_level` (ok. 2% braków) mogą być wartościami domyślnymi (P6). Wiek jest kompletny, ale ma 4 grube pasma. Surowo 9 tagów ma 82,9% swipe'ów, co może ściskać wariancję zainteresowań.
- **Widoczność cech:** możliwe, że wiek jest bardziej widoczny niż pola stylu życia. Pytanie do dostawcy (karta 2.2), niezweryfikowane.
- **Słownik tagów:** jeden recenzent (lead badawczy), nie w pełni ślepy, bez testu powtórnego. Plan trzech niezależnych, ślepych adnotatorów z `open-questions.md` (sekcja 3) nie został wykonany.
- **Specyfikacja zmieniana po obejrzeniu wyników** (audyt, walidacja tagów): stopnie swobody badacza. Raportujemy wszystkie warianty.
- **Technika:** brak GLMM (pooled logit ze SE klastrowanymi); ΔLL naiwne zawyża dowód; CV z jednym podziałem; CI w CV warunkowe na modelach foldów.
- **Q13 (D15):** definicja konfliktu bez zmian; grupa palenia dubluje pole `smoking`; zmiana wymaga ponownego zamrożenia kontraktu.
- **Q15:** CI samych przyrostów ΔLL to percentyle bez korekty obciążenia (np. 13,9 [2,3; 101,4]); dowodem są CI różnic, tasowanie i CV.
- **Q8, Q14, O5:** kody `lifestyle` (S/M/W) i palenia (V, O, Y) bez znaczenia w codebooku; `bussiness`: `decisions.md` mówi `hobby`, a `consensus_B.csv` `unclear` (skutek na wynik 0).
- **Drobne rozbieżności do ujednolicenia przed preprintem:**
  - dolna granica CI Jaccarda: notebook −0,0011, summary −0,0008;
  - IDF-Jaccard: notebook [−0,0009; 0,0094], summary [−0,0005; 0,0093];
  - `decisions.md` mówi o 5 niezgodnościach w zadaniu A z 4 dopiskami, a kontrakt o 8 nadpisaniach (nie mam `consensus_A.csv`);
  - p symetrii palenia: 0,65 w audycie (v0), 0,66 w v1.
- **Ujawnienie użycia AI (kryterium preprintu):**
  - Audyt i rebase wykonał agent Claude Code (Sonnet 5.5, sesje 2026-11-08/09). Instrumentem w analizie jest też klasyfikacja tagów przez agenta (D11/D19).
  - Pole „review człowieka” w `audit-fixes` zawiera `[DO ZROBIENIA]`, a w rebase jest puste. Log sesji z rebase jest „do wyeksportowania”, a log audytu eksportowany tylko częściowo.
  - Incydenty: `uv run --active` (usunięto i odtworzono `~/.venv`), `pkill -f ipykernel_launcher` (mogło zakończyć niezwiązane jądra).
  - To trzeba uzupełnić przed preprintem.

## 10. Wnioski dla pozostałych hipotez i dla preprintu

Wszystko poniżej to pytania do sprawdzenia, a nie fakty.
- Dominacja wieku i pary płci: czy H2 (demografia) i graf (reciprocity, hierarchy) pokazują ten sam kierunek? H1 daje OR 0,42 dla F→M i 1,65 dla M→F oraz karę za starszego odbiorcę.
- Próba H1 (92 754) to próba H2/H3a (93 717) minus 963 swipe'y. Trzeba utrzymać spójne liczby w tekście.
- Wspólne ograniczenia G1, G13 i rozdzielczość pola stylu życia dotyczą także H2/H3a. Czy opisać je raz w sekcji wspólnej?
- Słownik tagów v1 (kontrakt) wpływa na każdą hipotezę korzystającą z tagów. Czy H3a lub graf używają zainteresowań albo tagów stylu życia i na której wersji?
- Wynik negatywny z poprawnym uzasadnieniem jest oceniany na równi z potwierdzającym. H1 jest dobrym kandydatem na przykład takiej narracji.

## 11. Decyzje i uwagi Dominika z rozmowy

- Nie zapisano jeszcze żadnych decyzji „wyrzucamy / na plakat”.
- Dominik poprosił o przejście tylko przez najważniejsze i najciekawsze badania. Wybrane: H1-08 (z 07, 09), H1-05, H1-11, H1-10 (z 12), H1-14, H1-15, H1-17 (z 18, 19). Wybór wstępny zrobił Claude i nie jest to decyzja o treści preprintu.
- Poza karty nie wyszły: H1-01–04, H1-06, H1-13, H1-16. Ich propozycje miejsc w tabeli to sugestie.
- Kolejność omawiania nie została formalnie zatwierdzona.

## 12. Pytania do rozstrzygnięcia w rozmowie o wyborze treści

1. Czy tekst główny budujemy wokół jednego nagłówka („demografia wygrywa, deklarowane dopasowanie dodaje niewiele”), czy wokół dwóch wyników (kara za starszego odbiorcę i nierozstrzygnięte S vs Z)?
2. Czy w tekście głównym pokazujemy CV z definicją „pierwszy” i „ostatni”, czy tylko „ostatni”? Wybór zmienia obraz wyniku stylu życia (+0,0099 vs +0,0007).
3. Czy H1-17–19 (słownik) idą do tekstu głównego jako przykład wyniku nierozstrzygniętego, czy tylko do appendixu?
4. Co jest „bohaterem” plakatu: wiek jako kierunek (wymaga nowego wykresu), forest plot, czy histogram tasowania?
5. Czy przed preprintem uzupełniamy braki: ujawnienie AI i review człowieka, druga ocena tagów, wrażliwość z Hyderabadem, GLMM, wyjaśnienie Q13–Q15?
6. Jak spójnie opisać G1, G14 i słownik tagów w H1, H2 i H3a, żeby ograniczenia nie powtarzały się i nie przeczyły sobie?
7. Czy decyzja o definicji D15 (Q13) i o poprawce `bussiness` (Q14) zapada przed zamrożeniem preprintu?
