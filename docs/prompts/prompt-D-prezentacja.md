# Prompt D: prezentacja na red teaming M2 (Typst, 10–15 min, metodologia na pierwszym planie)

Jesteś agentem Claude Code w repozytorium `digital-media-analysis`. Budujesz **prezentację w Typst** na turniej red teamingu (M2), na podstawie szkicu preprintu `paper/preprint/main.tex` i istniejących wykresów. Zespół (Dominik Czech, Michał Jankowski, Jakub Smolarczyk) będzie redagował preprint i slajdy później, więc wszystko ma być **regenerowalne i śledzalne do rejestru twierdzeń**. Piszesz po polsku, zwięźle. Pytasz tylko tam, gdzie ten prompt każe się zatrzymać.

## 0. Cel i ton

Wyniki nie są imponujące i **nie na nich opiera się prezentacja**. Główna wartość to **metodologia wykonana poprawnie**: jak rozumowaliśmy, jak kontrolowaliśmy błędy, co sprawdziliśmy, co wycofaliśmy i gdzie jesteśmy słabi. Widownia to zespoły, które za chwilę będą nas atakować, więc ton jest pewny, precyzyjny i uczciwy: pokazujemy dowody poprawnej pracy i sami wskazujemy słabe punkty, zamiast ich ukrywać. Żadnego przechwalania się i żadnego wyolbrzymiania wyników.

Teza do przekazania: w danych aplikacji prawy swipe wiąże się głównie ze skłonnościami węzłów (kto swipe'uje, czyje profile są pokazywane). Z cech pary demografia przewyższa deklarowane dopasowanie, a staranność bio wiąże się z nim słabo. To zachowanie warunkowe na ekspozycji (G1), nie przyczyna i nie decyzja o najmie. Brak związku stylu życia po uwzględnieniu wieku to uzasadniony wynik negatywny, nie dowód braku znaczenia.

**Czas:** 10–15 min, cel 14 min. Slajdów głównych maksymalnie 18 (średnio ok. 47 s na slajd: slajdy metodologiczne krócej, slajdy z wynikiem dłużej), plus bonus i część zapasowa (poza czasem). Suma czasów w zarysie nie przekracza 14 min.

**Zakazane sformułowania** (jak w preprincie): „preferują", „wolą", „premia", „powoduje", „wygrywa", „dowodzi", „potwierdza gust", „replikacja Brucha i Newmana", „silna hierarchia akceptacji", „H1 obalona" (poprawnie: niepotwierdzona, kryterium spełnione w kierunku przeciwnym), „styl życia nie ma znaczenia", „wpływ", „dotyczy tylko kobiet", „dużo większy".

## 1. Reguły twarde

1. Gałąź: sprawdź `git branch -a` i `git log --oneline --graph -n 30`. Utwórz `feat/deck` z `feat/figures-slides` i zmerguj do niej `feat/preprint` (merge między gałęziami roboczymi jest dozwolony; **nie do `main`, bez `push`**). Konflikty rozstrzygaj tylko w `docs/ai-disclosure.md` i `reports/figures/captions.md`, zachowując wpisy obu stron. Przy innych konfliktach STOP.
2. `uv run --frozen`, nigdy `--active`. Zakaz `pkill`. Nie usuwaj `~/.venv`. Commity dozwolone, po jednym na logiczny krok.
3. Zero `bio` i `user_key`. Tylko agregaty, komórki ≥ 5. Nie commitujesz `data/`.
4. **Tryb read-only wobec analiz:** nie liczysz nowych badań, nie ruszasz kodu analiz, notebooków, `data/processed/`, `paper/preprint/main.tex` ani `reports/figures/`. Czytasz je.
5. **Liczby na slajdach wyłącznie z rejestru twierdzeń** (`docs/preprint/claims.yaml`), przez generowany plik `deck/claims.json` (sekcja 3). Liczba bez wpisu w rejestrze nie wchodzi na slajd. Pozycje `tylko-notatka` i „[własne]" nie wchodzą w ogóle.
6. **Bez pakietów zewnętrznych Typst** (`@preview/...`), chyba że są już zainstalowane lokalnie i działają offline. Własny, mały szablon w `deck/lib.typ`.
7. Nie obchodź blokad środowiska. Jeśli klasyfikator odmówi eksportu logu sesji, nie próbuj innej drogi: zapisz w `docs/ai-disclosure.md` wiersz z notatką „log do wyeksportowania ręcznie" i podaj mi w czacie gotową komendę (z zamazaniem adresów e-mail).
8. Na koniec: wiersz w `docs/ai-disclosure.md` (model i wersja z nagłówka sesji, zakres: `deck/`, skrypty, notatki prelegenta; „do weryfikacji przez człowieka").

## 2. Faza 0: bramki (zatrzymaj się, jeśli zawiodą)

1. `typst --version`, `typst fonts` (Lato i C059 są wymagane: tak zbudowano wykresy; przy braku zatrzymaj się i zapytaj).
2. Istnieją: `paper/preprint/main.tex`, `docs/preprint/{claims.yaml,claims.md,DISCREPANCIES.md,HUMAN_REVIEW.md,RUBRIC_CHECK.md}`, `scripts/{extract_claims.py,build_claims_tex.py}`, `reports/figures/typst/chart/F{1,2,3,5,6,7}_s*.svg` i `F4_poc.svg`, `reports/figures/{captions.md,GAPS.md,MANIFEST.md}`, `reports/figures/typst/_test.typ` (wzór rozmiaru strony 16:9; użyj **tego samego rozmiaru strony**).
3. Przeczytaj w całości `main.tex`, `claims.md`, `HUMAN_REVIEW.md`, `RUBRIC_CHECK.md`, `DISCREPANCIES.md`, `GAPS.md`, `docs/codebook.md`, `docs/data-contract-v1.md`, `docs/data-statement.md`, `docs/ai-disclosure.md`. Wylistuj dostępne pliki `docs/**/audit-fixes-*.md`, `docs/tag-validation/decisions.md` i `tests/graph/`. Sprawdź, czy `reports/figures/typst/_test.pdf` nie wisi w indeksie jako intent-to-add (`git rm -q --cached`, jeśli tak).

## 3. Mechanizm liczb (zanim zaczniesz slajdy)

- `scripts/build_claims_json.py` generuje `deck/claims.json` z `claims.yaml`, **importując formatowanie z `scripts/build_claims_tex.py`** (nie duplikuj reguł zaokrągleń). Dla każdego id: `display` (wartość z przecinkiem), `ci`, `value_ci` (jak w makrze `\claim`), `status`, `wersja_danych`, `zrodlo`.
- W Typst: `#let claims = json("claims.json")` oraz helpery `#c("id")`, `#cci("id")`, `#cv("id")` zwracające odpowiednie pola. Status i wersja danych na chipach slajdu pobieraj z rejestru, a nie wpisuj ręcznie.
- `scripts/check_deck_numbers.py`: w plikach `.typ` żadna liczba dziesiętna z przecinkiem ani liczba ≥ 100 nie występuje poza wywołaniami helperów (biała lista: numery slajdów, czasy, daty, nazwy wersji). `scripts/check_deck_phrases.py`: lista zakazanych sformułowań (zaimportuj z istniejącego linta preprintu). `scripts/check_deck_drift.py`: id użyte w decku, których nie ma w `claims.yaml` lub których nie ma już w `main.tex` (komentarze `% claim:` i makra `\claim`), jako ostrzeżenie.

## 4. Faza 1: zarys (STOP po niej)

Zapisz `deck/OUTLINE.md`: tabela slajd | komunikat (jedno zdanie) | czas | zawartość | źródła (id twierdzeń lub ścieżki plików) | który punkt metodologii pokazuje. Pokaż ją w czacie i czekaj na „akceptuję zarys".

**Struktura jest wyznaczona przez zespół i nie podlega zmianom** (agent może tylko zaproponować scalenia, jeśli suma czasów przekroczy 14 min): najpierw cel i teza, potem opis danych, potem ogólna metodologia, a potem **pojedyncze badania, z których każde schodzi do własnej metodologii i kończy się wynikiem z wykresem**.

**A. Cel i teza (1 slajd)**
1. Pytanie badawcze, trzy hipotezy (H1 styl życia vs wiek i zainteresowania, H2 płeć i wiek, H3a staranność bio), strumień grafowy (skłonności węzłów, wzajemność) i **teza** w jednym zdaniu. Na dole mała „mapa badań": pięć modułów, które za chwilę zobaczymy, w kolejności prezentacji.

**B. Dane (2 slajdy)**
2. Co mamy: źródło (anonimizowany eksport z RentFriends), sześć tabel, kto jest w danych (młoda, studencka, polska próba), co w danych **jest** (profile, swipe'y, matche, metadane rozmów), a czego **nie ma** (decyzja o najmie, treść wiadomości, zdjęcia), prywatność (tylko wyniki zagregowane, komórki ≥ 5). Liczby z rejestru.
3. Lejek i próby (T1 natywną tabelą Typst), wykluczenia ustalone z góry (Hyderabad), wersje danych v0 i v1 i ich skutek.

**C. Ogólna metodologia, wspólna dla wszystkich badań (3 slajdy)**
4. Jak mierzymy: operacjonalizacja (swipe A→B, prawy swipe jako wynik), reguła as-of (cechy z wersji profilu z dnia swipe'a, bez informacji z przyszłości) i jej granica (rozdzielczość do dnia), granice interpretacji (G1 ekspozycja przez feed, prawy swipe ≠ decyzja o najmie).
5. Jak chronimy się przed błędami: niezależność obserwacji (ten sam użytkownik w wielu parach, więc klastry dwustronne, bootstrap po nadawcach i odbiorcach, walidacja po nadawcach), estymatory (pooled główny, GLMM jako druga skala, wybór po obejrzeniu wyników przyznany wprost), język warunkowy na ekspozycji, statusy analiz (konfirmacyjne, pre-rejestrowane, post hoc, eksploracyjne) i co one dla nich oznaczają.
6. Instrument AI i uczciwość procesu: walidacja klasyfikacji tagów względem człowieka (T2 natywną tabelą: κ, reguła akceptacji, **zadanie B nie przeszło, więc zdecydował człowiek**, jeden recenzent jako jawna słabość), ujawnienie użycia AI (kto i do czego, incydenty z logów), odtwarzalność (sumy kontrolne danych, cache, rejestr twierdzeń z lintem liczb, polecenia odtworzenia).

**D. Pojedyncze badania (5 modułów, 10 slajdów).** Każdy moduł ma ten sam wzorzec dwóch slajdów:
- **Slajd „Jak badamy":** pytanie (jedno zdanie), zmienne i jednostka, model lub estymator tego badania, specyficzne zabezpieczenia i kontrole, kryterium przyjęte z góry (jeśli istnieje), status analizy, jedna rzecz zrobiona poprawnie z dowodem (plik lub id) i jedna znana słabość.
- Na slajdzie „Jak badamy" **nie powtarzaj** tego, co jest już na slajdach 4–6 (klastry, as-of, instrument AI). Odsyłaj jednym słowem („jak na slajdzie 5") i pokazuj tylko to, co jest specyficzne dla danego badania.
- **Slajd „Co wyszło":** wykres (same wykresy z `typst/chart/`), jedno zdanie-komunikat, chip statusu i wersji danych, „czego to nie znaczy".

Kolejność modułów (zgodna z tezą):
7–8. **Skłonności węzłów (graf, drabina M0–M3):** metodologia: dlaczego M1 jest punktem odniesienia, protokoły P1 i P2, zabezpieczenia przed wyciekiem (kolumny wyciekowe poza cechami, foldy po parach, statystyki liczone w foldzie, testy w `tests/graph/`), M4 wycofany. Wynik: F1 (kroki 1–3 na kolejnych stronach, jeśli czas pozwala), wstępny, bez CI i P2, dane v0.
9. **Wzajemność ponad skłonności (graf):** metodologia i wynik na **jednym** slajdzie (wyjątek od wzorca, bo metodologia jest krótka): uniwersum to wszystkie pary z obustronną decyzją, nie tylko matche (unikamy selekcji po wyniku), oczekiwane matche z M1 w cross-fittingu po parach, node bootstrap. Wynik: F6, eksploracyjny, cztery nierozróżnione wyjaśnienia, kalibracja niesprawdzona.
10–12. **Płeć i wiek (H2):** metodologia (macierz stawek z bootstrapem po nadawcach, pooled z kontrolami i GLMM jako druga skala, kierunek różnicy wieku zamiast „podobieństwa", walidacja po nadawcach i odbiorcach); wynik płci (F2, status eksploracyjny) i wynik wieku (F3, post hoc, nie replikacja H1).
13–14. **Styl życia i zainteresowania (H1):** metodologia (bloki po trzy zmienne, przyrost ΔLL z bootstrapem klastrowym, kryterium przyjęte w karcie M1 przed wynikami, tasowanie odbiorców, walidacja po nadawcach, 12 scenariuszy i wrażliwość na słownik tagów); wynik: F7, H1 niepotwierdzona, nierozstrzygnięty stosunek stylu życia do zainteresowań.
15–16. **Staranność bio (H3a):** metodologia (pre-rejestrowana reguła etykiet, margines praktycznego zera i MDE, trzy estymatory M1–M3, wrażliwość S1–S8, M4 niewykonalne z powodu identyfikacji w obrębie odbiorcy); wynik: F5, związek niezerowy, wielkość niepewna, maleje po kontroli aktywności.

**E. Zamknięcie (2 slajdy)**
17. Co łączy wyniki: tabela pięciu modułów (pytanie, wynik jednym zdaniem, status, wersja danych) i powrót do tezy.
18. Gdzie jesteśmy słabi i wiemy o tym: pięć miejsc z `RUBRIC_CHECK.md` i sekcji ograniczeń preprintu, każde jednym zdaniem z odesłaniem do dowodu. Samokontrola: co wycofaliśmy lub poprawiliśmy (M4, analiza lig, rozbieżności z `DISCREPANCIES.md`), tylko pozycje śledzalne do plików w repo (`audit-fixes-*.md`, `GAPS.md`, `DISCREPANCIES.md`, `decisions.md`). Co nie ma śladu w repo, nie wchodzi.

**F. Bonus i zapas (poza czasem)**
- **Bonus: ciekawostka z toru badań (analiza lig pożądania, robocze).** `F4_poc.svg` z czerwonym oznaczeniem „ROBOCZE: znany błąd mapowania indeksów, nie interpretujemy kształtu krzywej". Opis pomysłu (czy szansa odwzajemnienia maleje z różnicą pożądania). Bez wniosków i bez liczb z krzywej. Zgodny z preprintem: analiza wycofana. Oznaczony jako nieobjęty preprintem.
- **Slajdy zapasowe:** T3 (rejestr statusów analiz), po jednym slajdzie na każde z pięciu miejsc najbardziej narażonych na zarzut (z `RUBRIC_CHECK.md`, z uczciwą odpowiedzią i odsyłaczem do rejestru) oraz slajd z rozbieżnościami danych (`DISCREPANCIES.md`).

## 5. Faza 2: budowa (po akceptacji zarysu)

**Struktura plików:** `deck/lib.typ` (szablon), `deck/main.typ` (składa sekcje), `deck/sections/NN-*.typ` (po jednej sekcji, żeby zespół mógł edytować osobno), `deck/claims.json` (generowany), `deck/README.md` (jak budować i odświeżać), `deck/NOTES.md` (notatki prelegenta).

**Styl (wariant A: jasny, redakcyjny; ten sam co wykresy):** tło `#FBF7F2`, tusz `#1B1530`, tekst drugorzędny `#6B6480`, tor `#EDE7F3`, szary baza `#CFC6DD`, fiolet pośredni `#C9A6EE`, akcent `#A247E3`, ostrzeżenie `#D9534F` (tylko „ROBOCZE" i ostrzeżenia). Czcionki Lato (treść) i C059 (nagłówki), jak w wykresach. Rozmiary: tytuł-komunikat 34–40 pt, treść ≥ 20 pt, drobny druk (status, źródło) ≥ 14 pt. Jedna myśl na slajd, jedno zdanie-komunikat u góry, maksymalnie trzy krótkie punkty obok lub pod wykresem. Chip statusu (K, PR, PH, E, wstępne) i wersja danych w rogu każdego slajdu z wynikiem.

**Układ slajdów z wykresem:** wykresy to **same wykresy** (`reports/figures/typst/chart/F{n}_s{k}.svg`, przezroczyste tło, szerokość 1500 j.). Wstaw je w ≥ 75% szerokości strony, żeby tekst z SVG (30 px) nie spadł poniżej czytelności. Nad wykresem komunikat, pod nim dwie krótkie kolumny: „Jak to policzyliśmy" i „Czego to nie znaczy" (teksty z `captions.md` i rejestru, skrócone). Kroki kumulatywne (`_s1`, `_s2`, …) rozwiń na kolejne strony tylko dla F1 i F2; dla pozostałych użyj ostatniego kroku.

**Wzorzec modułu:** slajd „Jak badamy" i slajd „Co wyszło" mają stały układ w `lib.typ` (`#modul-metoda(...)`, `#modul-wynik(...)`), żeby wszystkie pięć modułów wyglądało tak samo. Na slajdzie „Jak badamy" pięć stałych pól: Pytanie, Zmienne i model, Zabezpieczenia, Status i kryterium, Poprawnie / Słabość. Pole „Poprawnie" ma zawsze wskazany dowód (plik lub id).

**Slajdy metodologiczne:** natywne elementy Typst (prostokąty, strzałki, `table`), bez obrazków. Jeden prosty schemat „droga od danych do wniosku" (dane → wykluczenia → as-of → próby → modele → odporność → rejestr twierdzeń) z jedną linią opisu pod każdym krokiem. T1, T2, T3 jako natywne tabele z `claims.json` (nie wklejaj PDF-ów z preprintu).

**Notatki prelegenta `deck/NOTES.md`:** dla każdego slajdu: czas, 3–5 punktów do powiedzenia (nie pełna proza, zespół będzie mówił własnymi słowami), zdanie przejścia do następnego slajdu, „Jeśli zapytają" z 1–2 krótkimi odpowiedziami i odsyłaczem do id w rejestrze lub pliku w repo. Na końcu tabela czasów z sumą.

## 6. Faza 3: kontrole

1. `typst compile deck/main.typ deck/main.pdf` bez błędów i bez ostrzeżeń o brakujących fontach lub obrazach. Liczba stron głównych ≤ 18 (+ bonus i zapas osobno).
2. **Obejrzyj każdą stronę jako obraz** (`typst compile --format png --ppi 80`): ucięte teksty, nakładanie, czytelność SVG, kontrast. Maksymalnie dwa cykle poprawek na slajd. Sprawdź w odcieniach szarości, czy chip statusu i ostrzeżenie „ROBOCZE" nadal się wyróżniają.
3. Trzy skrypty z sekcji 3 bez błędów. `scripts/refresh_deck.sh` uruchamia: generację `claims.json`, trzy kontrole, kompilację.
4. Kryteria: (a) każdy slajd ma jedno zdanie-komunikat, (b) wyniki zawsze z chipem statusu, wersją danych i „czego to nie znaczy", (c) żaden slajd nie sugeruje przyczynowości ani decyzji o najmie, (d) dane i metodologia (slajdy 2–6 oraz slajdy „Jak badamy" w modułach) zajmują łącznie co najmniej połowę czasu prezentacji, a **każdy moduł wyników ma przed sobą własny slajd metodologii** (wyjątek tylko dla modułu wzajemności), (e) każdy punkt „poprawnie" ma wskazany dowód (plik w repo lub id z rejestru) w `NOTES.md`.
5. `deck/README.md` mówi uczciwie, co odświeża się automatycznie po zmianie `main.tex` i rejestru (liczby, statusy, wersje danych na chipach i w tabelach), a co **nie**: tekst slajdów i notatek trzeba edytować ręcznie.

## 7. Zakończenie

Zapisz: `deck/main.pdf`, `deck/OUTLINE.md` (zaktualizowany), `deck/NOTES.md`, skrypty w `scripts/`. Wiersz w `docs/ai-disclosure.md` i eksport logu (pkt 1.7). Raport w czacie: liczba slajdów i suma czasu, wynik kontroli, pozycje, których nie dało się wskazać w repo (i zostały pominięte), odstępstwa od promptu. **Nie pisz, że coś jest zweryfikowane, jeśli tego nie sprawdziłeś.** Nie przygotowujesz kartoteki obrony (to osobne zadanie).
