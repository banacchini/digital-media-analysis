# Prompt A: wykresy do preprintu i prezentacji (RentFriends, M2)

Jesteś agentem Claude Code w repozytorium `digital-media-analysis` (pakiet `rentfriends`, kurs AMC, PWr). Twoim zadaniem jest zbudowanie sześciu figur (F1–F6) z **już zapisanych wyników badań**, w jednym spójnym stylu, w dwóch wariantach: `paper` (preprint) i `slide` (prezentacja HTML lub Typst, 16:9). Nie liczysz nowych badań. Piszesz po polsku, zwięźle, i pytasz tylko tam, gdzie ten prompt każe się zatrzymać.

## 0. Kontekst, który wyznacza treść wykresów

Zespół: Dominik Czech, Michał Jankowski, Jakub Smolarczyk. Wyniki idą na turniej red teamingu (M2): preprint (≤ 8 stron, celujemy w 6) i prezentacja 10–15 min. Wykresy są oceniane w kryterium „Jakość prezentacji: poprawne i zrozumiałe wykresy" oraz „Wnioskowanie: niepewność i ograniczenia".

**Teza przewodnia projektu** (wykresy mają ją nieść, nie przeczyć jej):
W danych aplikacji prawy swipe tłumaczą głównie propensje węzłów (kto swipe'uje i kogo się pokazuje). Z cech pary demografia (kierunek różnicy wieku, para płci) przewyższa deklarowane dopasowanie (styl życia, zainteresowania), a staranność bio wiąże się z nim słabo. Wszystko to jest zachowaniem warunkowym na ekspozycji przez feed (G1), nie przyczyną ani decyzją o najmie.

**Język i terminologia:** polski, przecinek dziesiętny („0,67"), „p.p." dla punktów procentowych, „OR" dla ilorazu szans, „prawy swipe", „nadawca", „odbiorca". **Zakazane w podpisach i opisach:** „preferują", „wolą", „premia", „powoduje", „wygrywa", „dowodzi", „potwierdza gust", „replikacja Brucha i Newmana", „silna hierarchia akceptacji". Dozwolone: „wiąże się z", „niższa stawka prawych swipe'ów", „zachowanie warunkowe na ekspozycji".

## 1. Reguły twarde

1. Gałąź `feat/figures` z `main`. Commity na tej gałęzi są dozwolone i wskazane (po jednej figurze, prefiks `viz:`). Bez `push`, bez merge do `main`.
2. `uv run --frozen`, nigdy `--active`. Zakaz `pkill`. Nie usuwaj ani nie odtwarzaj `~/.venv`.
3. Zero `bio` i `user_key` w czymkolwiek, co zapisujesz, drukujesz lub commitujesz. Tylko agregaty. Komórki o liczności < 5 maskuj.
4. **Tryb read-only:** nie zmieniasz `data/processed/`, notebooków ani kodu analiz (`src/rentfriends/h1*`, `h2*`, `h3a/`, `graph/`). Nie commitujesz `data/` ani cache. Nowy kod trafia do `src/rentfriends/viz/`, wyniki do `reports/figures/`. Możesz importować istniejące moduły (np. `h2_figs`, `h3a.audit_plots`), ale ich nie edytujesz.
5. **Żadnych nowych estymacji:** zero refitów modeli, zero nowego bootstrapu, zero nowych testów. Wszystko, czego brakuje, trafia do `reports/figures/GAPS.md` (co, dlaczego, jaki koszt obliczenia), a wykres powstaje bez tego elementu, z podpisem mówiącym wprost, czego nie ma.
   **Jedyny wyjątek (tylko F4):** wąskie przeliczenie opisowe, opisane w sekcji F4.
6. Każda liczba na wykresie pochodzi z cache lub JSON, nigdy z tego promptu ani z notatek. „Wartości kontrolne" w specyfikacjach służą wyłącznie do sprawdzenia. Gdy cache różni się od wartości kontrolnej poza zaokrągleniem, **wygrywa cache**, a rozbieżność wpisujesz do `GAPS.md` i zgłaszasz w raporcie końcowym. Nie naginaj danych do notatek.
7. Wczytuj pickle tylko z cache tego repozytorium (`data/interim/`).
8. Na koniec: wyeksportuj log sesji do `logs/ai/claude/<osoba>/` zgodnie z `logs/ai/README.md` i dopisz roboczy wiersz do `docs/ai-disclosure.md` (model i wersja z nagłówka sesji, zakres: moduł `viz/`, skrypty, podpisy; oznacz „do weryfikacji przez człowieka").

## 2. Faza 0: środowisko i dane (przed czymkolwiek)

1. `git status`, utwórz gałąź, sprawdź `uv` i matplotlib. Sprawdź, czy istnieją cztery notatki w `docs/aggregation/` (`h1-notatka-do-preprintu.md`, `h2-notatka-agregacyjna.md`, `H3a-notatka-wyniki.md`, `notatka_strumien_grafowy.md`). Jeśli nie, zatrzymaj się i poproś o ich skopiowanie. Przeczytaj je w całości, zanim zaczniesz.
2. **Wersja danych grafu.** Policz SHA-256 plików `data/processed/h1_analysis_dataset.parquet` (v0) i `h1_analysis_dataset_v1.parquet`. Porównaj z `docs/data-contract-v1.md` (v0 `7d15f84b…`, v1 `fdbc9d3e…`). Odczytaj z kodu `rentfriends/graph/data.py` (`verify_h1_sha256`), jaki hasz graf faktycznie weryfikuje. Notatka grafu podaje `1f0bb5b1…f3d771`, który nie pasuje do żadnego z dwóch. Zapisz wynik w `INVENTORY.md` i w Fazie 1 poinformuj mnie o nim. Podpisy figur z grafu (F1, F4, F6) dostają linię „Dane: v0", a H1–H3a „Dane: v1", ale potwierdzam to dopiero po Twoim raporcie.

## 3. Faza 1: inwentarz (STOP po niej)

Dla każdej figury F1–F6 znajdź źródło i opisz je w `reports/figures/INVENTORY.md`: ścieżka, format, klucze lub kolumny, N, czy są CI, jakiego rodzaju, czy dane wystarczą do narysowania figury ze specyfikacji, czego brakuje.

Znane lokalizacje (zweryfikuj, nie zakładaj):
- **H1:** pickle w `data/interim/h1_notebook/<sha12>/*.pkl` (m.in. `age_res`, `oof`, `cv_res`, `cv_lv`, `field_res`, `sens_df`), CSV/JSON w `reports/h1/rebase/` (m.in. `blocks_vi.csv`, dane do `dictionary_sensitivity.png`). Wykresy H1 są inline w notebooku (palette: `#A247E3`, `#8B34C4`, `#234CE0`, `#595959`, `#D5D2CB`, `#D9534F`).
- **H2:** `data/interim/h2/` przez `h2_cache.Cache`, moduł `h2_figs` (`STYLE`, `sex_matrix`, `age_or`, `bridge`, `estimators`, `cv_deltas`, `save_all`).
- **H3a:** `reports/h3a/audit_results.json`, `reports/h3a/export/` (`h3a_numbers.json`, `theme.json`, figury A–C), moduł `h3a.audit_plots`; cache w `data/interim/h3a/`.
- **Graf:** `reports/graph/numbers.json`. Wykresy lig i wzajemności są w notebooku wczytywane jako gotowe PNG (`fig_league_p_right.png`, `fig_league_reciprocate.png`, `fig_reciprocity_observed_vs_expected.png`), więc dane źródłowe mogą nie istnieć na dysku.

W inwentarzu dodatkowo: lista istniejących funkcji rysujących, które da się ponownie użyć, oraz dla F4 odpowiedź, czy leżą na dysku (a) efekty odbiorców z M1 w cross-fittingu i (b) wyniki obu swipe'ów dla par z decyzją obu stron.

**Zatrzymaj się po zapisaniu `INVENTORY.md` i `GAPS.md`.** Podsumuj mi w czacie tabelą: figura, źródło, status (wystarcza / częściowo / brak), uwagi. Czekaj na „akceptuję inwentarz".

## 4. Faza 2: styl (po akceptacji inwentarza)

Moduł `src/rentfriends/viz/style.py` zastępuje trzy istniejące style (H1 notebook, `h2_figs.STYLE`, `h3a theme.json`). Baza palety: `#A247E3` (fiolet), `#8B34C4` (atrament fioletu), `#234CE0` (niebieski), `#595959` (szary), `#D5D2CB` (kreska), `#D9534F` (koral).

Wymagania:
- **Redundancja kodowania:** każda seria ma osobny kształt znacznika lub styl linii, nie sam kolor.
- **Test czytelności:** wygeneruj `reports/figures/style_check.png` (próbnik palety w skali szarości oraz symulacji deuteranopii i protanopii). Jeśli fiolet i niebieski zlewają się w szarości, nie zmieniaj palety, tylko dołóż redundancję kształtu.
- **Skala OR:** zawsze log, linia odniesienia na 1, nigdy zero na osi.
- **Słupki** zaczynają od zera. Wykresy punktowe mogą mieć obciętą oś, ale z jawną adnotacją.
- **Rozmiary:** `paper` szerokość pełna 16 cm (jednokolumnowy `article`), połówkowa 7,8 cm, czcionka ≥ 8 pt w rozmiarze docelowym. `slide` 16:9, czcionka ≥ 14 pt, grubsze linie.
- **Formaty:** `paper` PDF wektorowy (`pdf.fonttype = 42`), `slide` SVG (do HTML i Typst), PNG 300 dpi jako zapas.
- Przecinek dziesiętny w etykietach i adnotacjach. Polskie znaki w fontach.
- Struktura wyjścia: `reports/figures/{paper,slide}/F{n}_{nazwa}.{pdf,svg,png}`; dane użyte do rysunku w `reports/figures/data/F{n}.json` (tylko agregaty).

## 5. Faza 3: figury (kolejność priorytetu: F1, F3, F2, F5, F4, F6)

Dla każdej figury: wczytaj dane, narysuj oba warianty, zapisz migawkę danych, dopisz wpis do `reports/figures/captions.md` (szkic podpisu po polsku: co pokazuje, estymator i skala, próba N, status analizy, wersja danych, **„Czego to NIE znaczy"** jedno zdanie, źródło w repo), uruchom kontrolę liczb, **obejrzyj wygenerowany obraz** i oceń go według sekcji 6. Maksymalnie dwa cykle poprawek na figurę. Commit po każdej.

### F1: Drabina modeli grafu (teza: propensje dominują)
- Wykres punktowy poziomy, logLoss (mniej = lepiej): naiwny, M0 (cechy pary), M1 (+ propensje nadawcy i odbiorcy), M2 (+ interakcja nadawca×odbiorca), M3 (LightGCN). **Bez M4** (M4 ≡ M1, wycofany).
- Adnotacje kroków: M0→M1, M1→M2, M2→M3.
- Wartości kontrolne: 0,5101 / 0,4987 / 0,3160 / 0,2801 / 0,2765; kroki −0,1827, −0,0359, −0,0036.
- Podpis musi zawierać: protokół P1 (transduktywny, znani nadawcy), **brak CI i brak P2**, że AUC 0,90 pochodzi z P1 i nie oznacza trafności dla nowego użytkownika, dane v0. Nie pokazuj AUC jako nagłówka.
- „Czego NIE znaczy": nie znamy gustów, to nie jest struktura preferencji.

### F2: Para płci (H2)
- Wykres interakcji: oś X płeć nadawcy (F, M), dwie serie: odbiorca F i odbiorca M, oś Y odsetek prawych swipe'ów z CI (bootstrap po nadawcach). Adnotacje luk w p.p.
- Wartości kontrolne: F→F 20,0 [17,4; 23,0], F→M 8,5 [6,2; 11,1], M→F 29,6 [24,8; 34,5], M→M 19,9 [16,2; 24,0]; luki 11,5 i 9,7 p.p.
- Bez słowa „premia". Płeć O poza wykresem (podaj w podpisie). Stawki ważone swipe'ami. Status: eksploracyjne (macierz widziana przed sformułowaniem H2).
- „Czego NIE znaczy": nie że ktoś „woli" kobiety, tylko zachowanie wśród profili pokazanych przez feed.

### F3: Kierunek wieku (H1 i H2)
- Panel a: nadawcy z pasma 18–20, odsetek prawych swipe'ów wg różnicy pasm odbiorca−nadawca (to samo pasmo, starszy o 1, 2, 3). Wartości kontrolne: 20,5 / 13,7 / 9,5 / 6,6%. CI z bootstrapu po nadawcach, **jeśli leżą w cache** (`age_res` w H1). Zaznacz „brak młodszych odbiorców (sufit pasma 18–20)".
- Panel b: forest OR z kontrolami (pooled, SE klastrowane dwustronnie), wersja kanoniczna: starszy o 1 pasmo, starszy o 2+, młodszy o 1. Wartości kontrolne: 0,67 [0,59; 0,74] / 0,41 [0,33; 0,50] / 0,92 [0,82; 1,04]. Źródło: most H1 w cache H2 (`h2_figs.bridge` lub odpowiednik).
- Panele pochodzą z różnych prób (H1 92 754, H2 93 717). Podaj oba N w podpisie i zgłoś, jeśli stawki z dwóch źródeł różnią się o więcej niż 0,1 p.p.
- „Czego NIE znaczy": nie że ludzie „wolą podobny wiek" (brak premii za młodszego, próba zdominowana przez 18–20); to kierunek, nie podobieństwo; wersja bez kontroli (0,62) jest tylko w tekście.

### F4: Hierarchia pożądania, krzywa wzajemności (strumień (c), Bruch i Newman 2018)
- **Tylko krzywa 2:** P(B→A prawo | A→B prawo) wg różnicy rang D(B)−D(A) w koszykach, w parach z obustronną decyzją. Krzywa 1 (P(prawy swipe) wg różnicy rang) **nie wchodzi** (jest w dużej mierze tautologią, bo D(u) to efekt odbiorcy).
- Linia średniej globalnej (ok. 28%), liczność par w każdym koszyku, przedziały Wilsona 95%.
- **Wyjątek od trybu read-only (jedyny w tym zadaniu):** jeśli w inwentarzu (a) i (b) leżą na dysku, wolno ci policzyć koszyki, liczności i przedziały Wilsona (agregacja opisowa, zero refitów). Zachowaj **dokładnie to samo koszykowanie i definicję D(u) co kod w notebooku (c)**, przeczytaj, jak traktuje nadawców bez węzła odbiorcy, i napisz to w podpisie. Wynik zapisz w `reports/figures/data/F4.json` z adnotacją „nowe, opisowe, nie z notebooka".
- **Fallback:** jeśli wejścia nie leżą na dysku, wstaw istniejący `fig_league_reciprocate.png` bez zmian do `reports/figures/paper/F4_league_FALLBACK.png`, w podpisie zaznacz niezgodny styl i brak CI, wpisz do `GAPS.md`, nie pytaj.
- Podpis musi zawierać: eksploracyjne, opisowe, bez oszacowania mocy („nie widzimy spadku" nie znaczy „nie ma spadku"), dane to swipe'y (tani sygnał), nie wiadomości (kosztowny sygnał), więc **to nie replikacja ani obalenie** Brucha i Newmana; warunkowanie na A→B prawo i obustronnej ekspozycji (G1, G15).

### F5: Staranność bio (H3a)
- Panel a: forest OR dla M1 (lme4), M2, M3 z 95% CI i pasmem marginesu praktycznego zera OR 0,905–1,105. Wartości kontrolne: M1 1,132 (1,028–1,247), M2 1,130 (1,044–1,222), M3 1,189 (1,070–1,320); AME (M2) 1,90 p.p. (0,70–3,11).
- Panel b: wrażliwość M2: S1, S2a, S2b, S3, S4, S5, S6, S7, kontrola aktywności odbiorcy, wiek+aktywność, słownik tagów v1, z CI tam, gdzie leżą w `audit_results.json`. Wyróżnij S2a (1,064, 0,972–1,165) i kontrolę aktywności (≈1,10).
- Skorzystaj z istniejących figur A–C i `audit_plots`, jeśli są lepsze od rysowania od zera, ale doprowadź je do wspólnego stylu.
- Podpis: „potwierdzony" oznacza różny od zera (dolna granica CI > 1), nie większy niż pomijalny; związek, nie efekt; prawy swipe ≠ decyzja o najmie; reguła pre-rejestrowana, analizy wrażliwości i audyt post hoc.

### F6: Wzajemność ponad propensje (graf (b))
- Dwa słupki (obserwowane 482 vs oczekiwane 341,8 matchy w 7 715 parach) z CI stosunku 1,410 [1,268; 1,544] (node bootstrap) jako adnotacją. Jeśli w `numbers.json` leżą dane 5 koszyków szansy, zrób wersję z koszykami. Jeśli nie, tylko dwa słupki z liczb, bez PNG.
- Podpis: status eksploracyjny (brak kryterium w prereg); oczekiwane liczone z M1 w cross-fittingu; CI nie obejmuje niepewności p̂; kalibracja p̂ w tym uniwersum niesprawdzona; cztery niedyferencjonowane wyjaśnienia (wspólny gust, feed G1, kalibracja, selekcja par); 246 matchy z jednym swipe'em poza próbą.

## 6. Kryteria akceptacji (każda figura musi przejść wszystkie)

1. Każda liczba na wykresie jest w `data/F{n}.json` i zgadza się z cache. Skrypt `scripts/check_figure_numbers.py` porównuje wartości kontrolne z cache i drukuje różnice. Test `tests/test_viz_numbers.py` obejmuje F1, F2, F3, F5, F6.
2. Oś z jednostką, zakres nieobcięty tam, gdzie to wprowadza w błąd, linia odniesienia (1 dla OR, bazowy odsetek dla stawek).
3. Niepewność widoczna albo podpis mówi wprost, że jej nie ma.
4. Estymator i skala podane (pooled / GLMM, OR na skali log).
5. N lub źródło próby w podpisie. Status (konfirmacyjne / pre-rejestrowane / post hoc / eksploracyjne) w podpisie. Wersja danych w podpisie.
6. Język zgodny z sekcją 0 (brak sformułowań zakazanych).
7. Czytelność: czcionki wg sekcji 4, legenda nie zasłania danych, wersja w skali szarości i symulacja daltonizmu nadal pozwalają odczytać serie.
8. Tylko agregaty, komórki ≥ 5.
9. Wersja `slide` ma tytuł-komunikat (jedno zdanie), wersja `paper` nie ma tytułu (podpis jest w LaTeX).

## 7. Zakończenie

Zapisz: `reports/figures/README.md` (jak odtworzyć: `uv run --frozen python -m rentfriends.viz.build --all`), `reports/figures/MANIFEST.md` (ID, plik, źródło, status: gotowe / fallback PNG / pominięte + powód), `captions.md`, `GAPS.md`, `style_check.png`. Wykonaj eksport logu i wpis do `ai-disclosure.md` (pkt 1.8). W czacie podaj raport końcowy: tabela figur, wynik kontroli liczb, lista rozbieżności cache vs wartości kontrolne, lista luk, wynik SHA z Fazy 0. **Nie pisz, że coś jest zweryfikowane, jeśli tego nie sprawdziłeś.**
