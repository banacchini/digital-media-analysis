# Prompt A3: wykresy na prezentację (Typst) i lekki lifting wariantu `paper`

Jesteś agentem Claude Code w repozytorium `digital-media-analysis`. Poprzedni agent zbudował figury F1–F6 w wariancie `paper` i `slide` (matplotlib) w `reports/figures/`. Twoje zadanie: (1) zbudować **nowe, atrakcyjne i intuicyjne wykresy slajdowe** jako SVG pod prezentację w **Typst**, z tych samych liczb, (2) wykonać **lekki lifting** wariantu `paper`. Prowadzący ocenił dotychczasowy styl jako nieestetyczny („paperowy"), więc celem jest czytelność i siła komunikatu, nie styl publikacji naukowej. Pytaj tylko tam, gdzie ten prompt każe się zatrzymać. Piszesz po polsku.

## 0. Kontekst

Teza projektu (wykresy mają ją nieść): w danych aplikacji prawy swipe tłumaczą głównie propensje węzłów (kto swipe'uje i kogo się pokazuje). Z cech pary demografia (kierunek różnicy wieku, para płci) przewyższa deklarowane dopasowanie (styl życia, zainteresowania), a staranność bio wiąże się z nim słabo. To zachowanie warunkowe na ekspozycji (G1), nie przyczyna i nie decyzja o najmie. Prezentacja ma 10–15 minut i jest pokazywana grupie na turnieju red teamingu.

**Język i terminologia:** polski, przecinek dziesiętny, „p.p.", „OR", „prawy swipe". **Zakazane:** „preferują", „wolą", „premia", „powoduje", „wygrywa", „dowodzi", „potwierdza gust", „replikacja Brucha i Newmana", „silna hierarchia akceptacji". Dozwolone: „wiąże się z", „niższa stawka prawych swipe'ów", „zachowanie warunkowe na ekspozycji".

## 1. Reguły twarde

1. Gałąź: `git switch -c feat/figures-slides feat/figures`. Commity wskazane (po jednej figurze, prefiks `viz:`). Bez `push`, bez merge do `main`.
2. `uv run --frozen`, nigdy `--active`. Zakaz `pkill`. Nie usuwaj `~/.venv`.
3. Zero `bio` i `user_key`. Tylko agregaty, komórki ≥ 5. Nie commitujesz `data/`.
4. **Tryb read-only:** nie zmieniasz kodu analiz, notebooków ani `data/processed/`. Nie liczysz nowych estymacji, bootstrapów ani modeli. Wejściem są **pliki `reports/figures/data/F*.json`** oraz cache, z którego one powstały. Brakujące dane do `GAPS.md`.
5. Każda liczba na wykresie pochodzi z JSON lub cache, nigdy z tego promptu. Wartości w tym prompcie to tylko wartości kontrolne. Rozbieżność: wygrywa cache, zgłaszasz w `GAPS.md` i w raporcie. Wartości pochodne (np. iloraz dwóch liczb z cache) wolno liczyć w generatorze, ale muszą być objęte kontrolą liczb i opisane w podpisie jako obliczone.
6. Na koniec wyeksportuj log sesji do `logs/ai/claude/<osoba>/` (usuń e-maile) i uzupełnij wiersz w `docs/ai-disclosure.md`.

## 2. Faza 0: środowisko

Sprawdź `git status`, istniejące `reports/figures/{data,paper,slide}`, `captions.md`, `GAPS.md`, `src/rentfriends/viz/`. Sprawdź `typst --version` i listę fontów (`typst fonts`). **Czcionki w SVG muszą istnieć w środowisku Typst**: wybierz jedną rodzinę bezszeryfową (np. Inter, Source Sans 3, IBM Plex Sans, a przy braku Liberation Sans lub DejaVu Sans) i opcjonalnie jedną szeryfową na nagłówki, zapisz wybór w `viz/slides_style.py`. Jeśli `typst` nie jest zainstalowany, STOP i powiedz, bo wtedy sprawdzenie renderu nie będzie możliwe.

## 3. Styl slajdowy (wariant A: jasny, redakcyjny)

Paleta: tło `#FBF7F2`, tusz `#1B1530`, tekst drugorzędny `#6B6480`, tor słupka `#EDE7F3`, szary baza `#CFC6DD`, fiolet pośredni `#C9A6EE`, akcent `#A247E3`, ostrzeżenie `#D9534F` (tylko dla znacznika „robocze" i ostrzeżeń).

Zasady:
- **Jedna myśl na slajd.** Nad figurą zdanie-komunikat (jedno zdanie, szeryfowe lub 500 weight).
- **Jeden akcent kolorystyczny.** Element będący komunikatem w fiolecie, kontekst w szarościach i jaśniejszych fioletach.
- **Etykiety bezpośrednio przy elementach.** Bez legend, bez siatek, bez osi tam, gdzie wartości są podane przy słupku. Ramki figur nie istnieją.
- **Jedna liczba „bohater" na slajd,** duża.
- **Zastrzeżenia (próba, estymator, status, wersja danych, „czego to NIE znaczy") w stopce,** drobniejszym drukiem, ale czytelnie.
- **Rozmiary:** viewBox 1600×900. Tekst ≥ 30 px (≈ 18 pt na slajdzie 33,87 cm), nagłówek 56–64 px, liczba bohater ≥ 160 px.
- Tylko elementy SVG, które Typst renderuje poprawnie: `rect`, `circle`, `line`, `text`, `path`, `g`. Bez filtrów, cieni, gradientów, animacji CSS i `foreignObject`. Teksty w wybranym foncie.
- **Kroki:** każda figura eksportuje kumulatywne warianty `F{n}_s1.svg, F{n}_s2.svg, …` o identycznej geometrii (żeby Typst mógł je podmieniać przy odsłanianiu). Liczba kroków 2–4.
- Wyjście: `reports/figures/typst/F{n}_s{k}.svg`, miniatury PNG `…/preview/` (do przeglądu), dane w `reports/figures/data/`.

## 4. Formy figur (te same liczby co dotąd; wartości kontrolne w nawiasach)

- **F1: drabina modeli.** Słupki „spadek logLoss względem zgadywania (0,510)": cechy pary 0,011; + propensje 0,194 (akcent); + interakcje 0,230; + LightGCN 0,234 (wartości pochodne: 0,5101 − logLoss modelu). Pill „skok N× większy niż cechy pary" liczony w generatorze (≈ 17×, wartość pochodna). Stopka: protokół P1, bez CI, dane v0 (wersja niezweryfikowana). Podpis mówi „skok logLoss", nie „trafność". Kroki: 1 tylko cechy pary, 2 + propensje, 3 + reszta.
- **F2: para płci.** Cztery tablice 10×10 kropek (nadawca F lub M × odbiorca F lub M), liczba wypełnionych kropek = stawka zaokrąglona do pełnych na 100, pod każdą dokładna stawka i CI z cache (F→F 20,05, F→M 8,52, M→F 29,60, M→M 19,93; CI jak w cache). Podpis: „na 100 swipe'ów, zaokrąglone". Luki 11,5 i 9,7 p.p. jako adnotacja z różnicy punktów, bez CI i bez słowa „premia". Płeć O poza figurą, zaznacz w stopce.
- **F3: kierunek wieku.** Mapa cieplna 4×4 stawek prawych swipe'ów (wiersze: pasmo nadawcy, kolumny: pasmo odbiorcy), jeden odcień fioletu (jasny = mała stawka), komórki z n < 5 maskowane, liczby w komórkach, wiersz 18–20 wyróżniony ramką. Dane z cache H2 (`z2_matrix-*.pkl`, kolumny `sender_band, receiver_band, n, k, rate, suppressed`). Obok adnotacja „z 18–20 do tego samego pasma: 20,5%; do starszego o 3 pasma: 6,6%" (wartości z cache) i OR z kontrolami jako jedna linia stopki (0,67 / 0,41 / 0,92, pooled, SE klastrowane dwustronnie). Adnotacja: „65% profili to 18–20 (sufit): efekt to głównie nadawcy 18–20". Nie „wolą podobny wiek".
- **F5: staranność bio.** Liczba bohater „+1,9 p.p." (AME, M2) z przedziałem 95% (0,7–3,1) na osi p.p. z pasmem pomijalności ±1,5 p.p., niżej mała lista punktów wrażliwości M2 (S1, S2a, S2b, S3, S4, S5, S6, S7, kontrola aktywności, wiek + aktywność) z CI tam, gdzie są w cache, S2a i aktywność wyróżnione. Podpis: „potwierdzony" = różny od zera, wielkość niepewna względem marginesu; związek, nie efekt.
- **F6: wzajemność ponad propensje.** Dwie tablice kropek **na 1000 par** (4,4% vs 6,2% par kończy się matchem: oczekiwane 341,8 i obserwowane 482 z 7 715 par), zaokrąglone do pełnych kropek (opisz zaokrąglenie). Adnotacja: stosunek 1,41 [1,27; 1,54] (node bootstrap), „eksploracyjne". Stopka: CI nie obejmuje niepewności p̂, kalibracja niesprawdzona, cztery niedyferencjonowane wyjaśnienia (wspólny gust, feed, kalibracja, selekcja par).
- **F7: kryterium główne H1 (nowa figura, jeśli dane leżą w `reports/h1/rebase/*.csv` lub cache H1; w przeciwnym razie wpisz do `GAPS.md` i pomiń).** Jeden pasek 100% „udział w sumie przyrostów dopasowania (ΔLL)": wiek 90,6%, styl życia 5,5%, zainteresowania 3,9% (wartości kontrolne, wygrywa cache). Podpis: „przyrost dopasowania, nie procent wyjaśnionej wariancji". Wariant `paper`: forest różnic ΔLL z CI (styl życia − wiek+zainteresowania: −524,1 [−905,6; −323,4] jako wartość kontrolna). Bez kodu przyczynowego, „H1 niepotwierdzona".
- **F4 (POC, tylko slajd, nigdy w preprincie).** Plik `F4_poc.svg` osadza istniejący PNG z notebooka (c) (`reports/graph/fig_league_reciprocate.png`) bez zmian w ramce z **wyraźnym czerwonym znacznikiem „ROBOCZE: znany błąd mapowania indeksów, nie interpretujemy kształtu krzywej"** i krótkim opisem pomysłu (Bruch i Newman: czy szansa odwzajemnienia maleje z różnicą pożądania). Bez wniosków, bez słowa „replikacja", bez liczb z krzywej. W `captions.md` odnotuj, że F4 jest wyłącznie slajdem „ciekawostka z toru badań".

## 5. Lifting wariantu `paper`

W `viz/style.py` wariant `paper`: etykiety bezpośrednio zamiast legend tam, gdzie to możliwe, usunięte ramki i ciężkie siatki, łagodniejsza paleta z tej samej rodziny, ten sam układ i te same nazwy plików (`paper/F{n}_*.pdf`), żeby preprint nie wymagał zmian. Zachowaj wymagania: log-skala OR z linią na 1, CI widoczne lub jawnie nieobecne, redundancja kodowania (kształt znacznika lub styl linii), czytelność w skali szarości. Regeneruj PDF-y i uruchom kontrolę liczb. F7 (jeśli powstała) dostaje wariant `paper`.

## 6. Kryteria akceptacji

1. Każda liczba na wykresie jest w `data/F{n}.json` i zgadza się z cache. `scripts/check_figure_numbers.py` obejmuje F1, F2, F3, F5, F6 i F7 oraz wartości pochodne (np. ilorazy); test w `tests/test_viz_numbers.py` przechodzi.
2. Komunikat figury da się streścić jednym zdaniem i to zdanie jest nad figurą.
3. Niepewność widoczna lub podpis mówi wprost, że jej nie ma.
4. Stopka zawiera próbę N, estymator lub protokół, status analizy (konfirmacyjne / pre-rejestrowane / post hoc / eksploracyjne) i wersję danych.
5. Brak sformułowań zakazanych (test w teście podpisów).
6. Czytelność: tekst ≥ 30 px w viewBox 1600×900; sprawdzenie w skali szarości i symulacji daltonizmu nadal pozwala odczytać komunikat.
7. **Render w Typst:** zbuduj próbny dokument `reports/figures/typst/_test.typ`, który osadza wszystkie `*_s*.svg` na slajdach 16:9, skompiluj do PDF i **obejrzyj strony jako obrazy**. Sprawdź fonty, ucięte teksty i położenie. Maksymalnie dwa cykle poprawek na figurę.
8. Tylko agregaty, komórki ≥ 5.

## 7. Faza 3: kolejność i commity

Priorytet: F1, F3, F2, F5, F6, F7, F4 (POC), a na końcu lifting `paper`. Po każdej figurze: oba warianty (`typst` SVG i `paper` PDF, jeśli dotyczy), migawka danych, wpis do `captions.md`, kontrola liczb, podgląd obrazu, commit.

## 8. Zakończenie

Zapisz: aktualizację `reports/figures/{README,MANIFEST,captions,GAPS}.md`, `viz/slides_style.py`, generator `src/rentfriends/viz/slides.py`, polecenie odtworzenia (`uv run --frozen python -m rentfriends.viz.build --slides --paper`). Eksport logu i wpis do `ai-disclosure.md`. Raport w czacie: tabela figur (gotowe / pominięte + powód), wynik kontroli liczb, wynik kompilacji Typst, rozbieżności i luki. **Nie pisz, że coś jest zweryfikowane, jeśli tego nie sprawdziłeś.** Nie budujesz samej prezentacji (to osobne zadanie).
