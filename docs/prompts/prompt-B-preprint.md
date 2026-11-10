# Prompt B: preprint (LaTeX, po polsku, cel 6 stron, limit twardy 8)

Jesteś agentem Claude Code w repozytorium `digital-media-analysis` (pakiet `rentfriends`, kurs AMC, PWr). Piszesz **szkic preprintu** z już istniejących wyników. Zespół (Dominik Czech, Michał Jankowski, Jakub Smolarczyk) będzie ten szkic redagował, a tekst zostanie **jawnie oznaczony jako szkic wygenerowany przez AI** w sekcji o ujawnieniu użycia AI. Piszesz po polsku, zwięźle, i zatrzymujesz się tylko w miejscach wskazanych w tym prompcie.

## 0. Czego nie robisz

- Nie liczysz nowych badań, nie zmieniasz kodu analiz, nie ruszasz `data/processed/` ani notebooków.
- Nie wprowadzasz żadnej liczby, której nie da się wskazać w cache, JSON lub notebooku (patrz hierarchia źródeł w sekcji 3).
- Nie cytujesz niczego spoza zamkniętej listy w sekcji 6.
- Nie stosujesz zabiegów mających utrudnić wykrycie tekstu generowanego przez AI. Tekst jest jawnie szkicem AI, redagują go ludzie, a pochodzenie opisuje sekcja o ujawnieniu AI.
- Nie przedstawiasz wyników jako przyczynowych ani jako decyzji o najmie.

## 1. Reguły twarde

1. Gałąź: `git switch -c feat/preprint feat/figures` (figury F1–F3, F5, F6 są na `feat/figures`, a nie na `main`). Commity na tej gałęzi dozwolone i wskazane, po jednym na logiczny krok. **Bez `push`, bez merge do `main`.**
2. `uv run --frozen`, nigdy `--active`. Zakaz `pkill`. Nie usuwaj i nie odtwarzaj `~/.venv`.
3. Zero `bio` i `user_key`. Tylko agregaty, komórki ≥ 5. Nie commitujesz `data/`.
4. Wszystkie nowe pliki: `paper/preprint/` (LaTeX), `docs/preprint/` (rejestr, rozbieżności, kontrole), `scripts/` (lint). Nie edytujesz `reports/figures/` (to praca poprzedniego agenta); czytasz stamtąd pliki PDF figur.
5. Na koniec wyeksportuj log sesji do `logs/ai/claude/<osoba>/` zgodnie z `logs/ai/README.md` (usuń z niego adresy e-mail) i uzupełnij wiersz w `docs/ai-disclosure.md` (model i wersja z nagłówka sesji, zakres: szkic preprintu, rejestr twierdzeń, skrypty lint; „do weryfikacji przez człowieka").

## 2. Faza 0: bramki (zatrzymaj się, jeśli którakolwiek zawiedzie)

1. `latexmk`, `pdflatex` (lub `lualatex`) i pakiet `babel` z polskim są dostępne i poprawnie składają próbny dokument z polskimi znakami. Jeśli nie, STOP i zapytaj.
2. Istnieją cztery notatki w `docs/aggregation/` (`h1-notatka-do-preprintu.md`, `h2-notatka-agregacyjna.md`, `H3a-notatka-wyniki.md`, `notatka_strumien_grafowy.md`) oraz `docs/codebook.md`, `docs/data-contract-v1.md`, `docs/data-statement.md`, `docs/rentfriends_hipotezy_karta_eksploracji.md`.
3. Istnieją `reports/figures/paper/F1…F3,F5,F6` (PDF), `reports/figures/data/F*.json`, `reports/figures/captions.md`, `reports/figures/GAPS.md`, `reports/figures/MANIFEST.md`. Przeczytaj je wszystkie. **Przeczytaj w całości cztery notatki**: zawierają „wolno napisać" i „zakazane zdania" dla każdego strumienia.
4. Wynik bramek zapisz w jednym zdaniu w czacie i idź dalej.

## 3. Faza 1: rejestr twierdzeń (STOP po niej)

Zbuduj `docs/preprint/claims.yaml` i czytelny `docs/preprint/claims.md`. Każdy wpis to jedno twierdzenie z liczbą:

```
id, strumien (H1|H2|H3a|graf|dane), tresc_dozwolona (polskie zdanie), wartosc, ci, estymator, skala (OR|p.p.|logLoss|…),
proba_N, wersja_danych (v0|v1), status (konfirmacyjne|pre-rejestrowane|post hoc|eksploracyjne),
zrodlo (ścieżka + klucz), weryfikacja (cache|json|notebook|tylko-notatka), figura_lub_tabela,
zakazane_sformulowania, zastrzezenie, do_weryfikacji_przez_czlowieka (tak/nie + dlaczego)
```

**Hierarchia źródeł liczb:** (1) cache i JSON (`reports/figures/data/*.json`, `reports/h3a/audit_results.json`, `reports/h3a/results.json`, `reports/graph/numbers.json`, `reports/h1/rebase/*`, `data/interim/*`), (2) renderowane notebooki, (3) notatki, **tylko** dla statusów, kontekstu i brzmienia. Liczba widoczna wyłącznie w notatce ma `weryfikacja: tylko-notatka` i **nie wchodzi do tekstu** bez jawnej zgody. Pozycje oznaczone w notatkach „[własne]" i hipotezy nieudokumentowane w repo (np. różnica luk w p.p. z CI, niedoszacowanie wieku przez błąd klasyfikacji) nie wchodzą w ogóle.

**Zasady zaokrągleń:** w rejestrze pełna precyzja z cache, w tekście: OR i ΔLL do 2 miejsc po przecinku (przy ΔLL i logLoss do dokładności źródła), odsetki do 1 miejsca, p.p. do 1 miejsca. Przecinek dziesiętny. Wygrywa cache (np. F→F 20,05 → „20,1" lub „20,0" tak jak wskazuje reguła zaokrąglania; wpisz regułę do `claims.md`).

**Minimalny zestaw twierdzeń** (dopisz, co uznasz za konieczne dla spójności):
- Dane (T1): lejek 116 414 → 95 144 → 94 295 → 93 717 → 92 754; próby poszczególnych strumieni; 7 715 par z obustronną decyzją i 482 matche (graf).
- Graf (a): logLoss naiwny / M0 / M1 / M2 / M3 i kroki; zastrzeżenia: protokół P1, brak CI i P2, M4 wycofany (≡ M1).
- Graf (b): 482 vs 341,8, stosunek 1,41 [1,27; 1,54], eksploracyjne, cztery niedyferencjonowane wyjaśnienia.
- Graf (c): **jedno zdanie** „analiza lig wycofana z powodu błędu w mapowaniu indeksów, do powtórzenia" (źródło: `reports/figures/GAPS.md`, pozycja o F4). Zero liczb i wniosków z krzywej.
- H2: macierz płci (4 stawki z CI), luki jako różnica punktów (bez CI, zaznacz), gradient wieku nadawców 18–20 (4 stawki z CI), OR kanoniczne z kontrolami (starszy o 1 pasmo, o 2+, młodszy o 1) z estymatorem (pooled, SE klastrowane dwustronnie), zdanie o GLMM jako skali warunkowej.
- H1: kryterium główne (różnica przyrostów ΔLL ze stylem życia jako blokiem, CI), udział wieku w sumie przyrostów, AUC poza próbą dla stylu życia (blok ostatni vs pierwszy), wynik „styl życia vs zainteresowania nierozstrzygnięty" i zależność od słownika tagów.
- Walidacja instrumentu AI (T2): mapowanie tagów (zadanie A) κ i zgodność, kategoryzacja (zadanie B) κ i zgodność ważona vs reguła ≥ 95% (niespełniona), jeden recenzent, nie w pełni ślepy.
- H3a: wynik główny (M1 lme4, M2, M3, AME w p.p.), reguła etykiet z jej zastrzeżeniem („potwierdzony" = różny od zera), margines praktycznego zera, wrażliwość S2a i kontrola aktywności, M4 niewykonalny (17 odbiorców < próg 30), M5 i M6 po jednym zdaniu.
- Ograniczenia wspólne: G1 (ekspozycja przez feed), prawy swipe ≠ decyzja o najmie, wąska próba (65% profili 18–20), rozdzielczość pól stylu życia (74–81% braków), as-of (D7), jeden recenzent tagów.

**Rejestr rozbieżności** `docs/preprint/DISCREPANCIES.md`: wpisz, **nie rozstrzygaj po cichu**. Znane: OR „starszy o 2+" 0,36 vs 0,35; dolna granica CI Jaccarda −0,0011 vs −0,0008 i IDF [−0,0009; 0,0094] vs [−0,0005; 0,0093]; p symetrii palenia 0,65 vs 0,66; N próby wieku 93 717 (cache `age_res`) vs 92 754 w notatce H1; 482 matche i 7 715 par (graf) vs 487 i 7 790 (karta M1); hasz parquetu grafu (`1f0bb5b1…`) niezgodny z v0 i v1, graf liczony na v0; etykieta M1 w `results.json` („brak oszacowania") vs blok `lme4`; różnice „decisions.md" vs kontrakt v1 (4 vs 8 nadpisań w zadaniu A); oraz każda napotkana przez Ciebie.

**Dane wersji:** graf = v0, wersja pliku niezweryfikowana. H1–H3a = v1. Różnią się tylko kolumny pochodne od tagów. Opisz to jednym zdaniem w sekcji danych i w ograniczeniach.

**STOP po fazie 1.** W czacie podaj: tabelę rejestru (id, wartość, status, weryfikacja), listę rozbieżności, listę pozycji `tylko-notatka` wykluczonych z tekstu, trzy propozycje tytułu. Czekaj na „akceptuję rejestr" i wybór tytułu.

## 4. Faza 2: szkielet i tabele (po akceptacji rejestru)

Szablon: `paper/preprint/main.tex`, klasa `article`, A4, 11 pt, jedna kolumna, marginesy 2,5 cm, `babel[polish]`, `booktabs`, `graphicx`, `hyperref`, bibliografia numeryczna, `refs.bib`. Zero zewnętrznego pliku stylu. Autorzy: Dominik Czech, Michał Jankowski, Jakub Smolarczyk. Kompilacja: `latexmk -pdf`.

**Liczby w tekście wyłącznie przez makra** generowane z rejestru: `scripts/build_claims_tex.py` tworzy `paper/preprint/claims.tex` z definicjami `\claim{id}` (np. „1,13 (95\% CI 1,04–1,22)"). W `claims.md` zapisz tabelę makro → treść, żeby zespół wiedział, co edytuje.

**Budżet stron (cel 6, limit 8, bibliografia wliczona, bez appendixu):**
1. Pytanie, teza, struktura: 0,5
2. Dane i próba (T1): 0,75
3. Metody i walidacja instrumentu AI (T2): 1,0
4. Wyniki: 2,25 (propensje i wzajemność F1, F6; demografia F2, F3; styl życia i zainteresowania T3, opcjonalnie F7; bio F5; lig jedno zdanie)
5. Ograniczenia i przewidywane zarzuty: 0,75
6. Ujawnienie AI i odtwarzalność: 0,4
7. Bibliografia: 0,35

**Tezę przewodnią** przeniesiesz z tej definicji: W danych aplikacji prawy swipe tłumaczą głównie propensje węzłów (kto swipe'uje i kogo się pokazuje). Z cech pary demografia (kierunek różnicy wieku, para płci) przewyższa deklarowane dopasowanie (styl życia, zainteresowania), a staranność bio wiąże się z nim słabo. To zachowanie warunkowe na ekspozycji (G1), nie przyczyna i nie decyzja o najmie. Wynik negatywny dla stylu życia opisz jako poprawnie uzasadniony wynik, nie porażkę.

**Figury:** F1, F6, F2, F3, F5 jako `\includegraphics` z `reports/figures/paper/*.pdf`, podpisy ze szkiców w `captions.md` (możesz je skracać, nie zmieniając treści ostrzeżeń). Jeśli istnieje `F7` (forest H1), użyj go; jeśli nie, H1 idzie do T3 i tekstu. **Tabele:** T1 lejek i próby, T2 walidacja tagów, T3 rejestr statusów analiz (konfirmacyjne / pre-rejestrowane / post hoc / eksploracyjne) z kluczowym wynikiem i estymatorem.

Commit: szkielet kompiluje się z placeholderami.

## 5. Faza 3: tekst

- Jedno twierdzenie na akapit, komentarz `% claim: <id>` nad akapitem. Struktura wyniku: pytanie → wynik → niepewność → ograniczenie. Zdania krótkie, konkretne, bez ozdobników.
- Zakres pewności jawnie: „wiąże się z", „niższa stawka prawych swipe'ów", „zachowanie warunkowe na ekspozycji". **Zakazane:** „preferują", „wolą", „premia", „powoduje", „wygrywa", „dowodzi", „potwierdza gust", „replikacja Brucha i Newmana", „silna hierarchia akceptacji", „H1 obalona" (poprawnie: niepotwierdzona, kryterium spełnione w kierunku przeciwnym), „styl życia nie ma znaczenia".
- **Sekcja ograniczeń uprzedza zarzuty**, które notatki oceniają jako najmocniejsze, i odpowiada na nie uczciwie (bez przesady, z odwołaniem do rejestru): M1 jako baseline dla „struktury" (interakcje cech, feed), brak CI i P2 w grafie i niezweryfikowana wersja danych, kalibracja p̂ w (b), brak identyfikacji wewnątrz odbiorcy w H3a (M4), kontrola aktywności i S2a, sufit 18–20 i brak niezależnej replikacji wieku między H1 a H2, wybór estymatora po wyniku (D18 vs pooled) z uzasadnieniem, jeden recenzent tagów i specyfikacja zmieniana po obejrzeniu wyników.
- **Ujawnienie AI i odtwarzalność:** (a) kto i do czego użył Claude Code (kod pomocniczy, figury, ten szkic; model i wersja z logów), (b) instrument AI w badaniu (klasyfikacja tagów) i jego walidacja (T2), (c) incydenty z logów (`uv run --active`, `pkill`) jedną linią, (d) co zweryfikowali ludzie, a co jest „do weryfikacji", (e) ścieżka do logów, (f) dostępność: repozytorium https://github.com/banacchini/digital-media-analysis, kod i agregaty, dane wierszowe i `bio` nie są udostępnione (data statement), polecenia odtworzenia figur i liczb.
- **`docs/preprint/HUMAN_REVIEW.md`:** lista każdego miejsca, w którym interpretacja pochodzi z notatek lub poprzednich agentów i nie była zweryfikowana przez człowieka (np. założenie identyfikacyjne w H2, interpretacja M2 vs M3 w H3a, mechanizm kary za starszego odbiorcę). Przy każdym podaj pytanie, na które zespół musi umieć odpowiedzieć na obronie, i oznacz miejsce w tekście komentarzem `% TODO-human:`.

## 6. Bibliografia (lista zamknięta; nic poza nią)

Bruch i Newman 2018 (analiza lig pożądania), Bates, Mächler, Bolker, Walker 2015 (lme4), Cameron, Gelbach, Miller 2011 (klastrowanie dwustronne), He i in. 2020 (LightGCN), Cohen 1960 (κ). Zweryfikuj każdą pozycję w sieci (autorzy, rok, tytuł, wydawca, DOI) przed wpisaniem do `refs.bib`. Jeśli nie potwierdzisz, wpisz `TODO-verify` w polu `note` i zgłoś mi w raporcie, bez zgadywania i bez dodawania innych źródeł.

## 7. Faza 4: kontrole

1. `latexmk -pdf` bez błędów i bez ostrzeżeń o brakujących odnośnikach; liczba stron: cel 6, limit 8.
2. `scripts/check_preprint_numbers.py`: każda liczba dziesiętna w tekście głównym i tabelach pochodzi z makra `\claim` lub jest na jawnej białej liście (daty, numery sekcji); wynik w raporcie.
3. Lint zakazanych sformułowań (lista z sekcji 5).
4. Spójność podpisów figur z `captions.md` i wersji danych z rejestrem.
5. `docs/preprint/RUBRIC_CHECK.md`: tabela kryteriów 4.3 z AMC-1 (realizacja tematu, metodologia i walidacja, wnioskowanie, odtwarzalność i rzetelność, jakość prezentacji) z uczciwą oceną, gdzie szkic jest słaby i czego brakuje.
6. Lista pięciu miejsc najbardziej narażonych na zarzut w turnieju (do użycia później przy kartotece obrony).

## 8. Zakończenie

Zapisz: `paper/preprint/main.pdf`, `docs/preprint/{claims.yaml,claims.md,DISCREPANCIES.md,HUMAN_REVIEW.md,RUBRIC_CHECK.md}`, skrypty w `scripts/`. Wykonaj eksport logu i wpis do `ai-disclosure.md` (pkt 1.5). Raport w czacie: liczba stron, wynik kontroli, rozbieżności, pozycje `TODO-verify` i `TODO-human`. **Nie pisz, że coś jest zweryfikowane, jeśli tego nie sprawdziłeś.** Nie przygotowujesz kartoteki obrony (to osobne zadanie na końcu).
