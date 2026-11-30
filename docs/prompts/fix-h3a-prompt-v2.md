# Prompt (v2): naprawa H3a po audycie

## Rola i kontekst

Pracujesz w repo RentFriends (kurs AMC, PWr). H3a: *staranność bio odbiorcy (niepuste bio, długość) wiąże się z prawym swipe'em*. Kod: `src/rentfriends/h3a/` (`analysis.py`, `level3.py`, `summary.py`), notebook `H3a-rendered.ipynb` (parametryzowany papermill), `reports/h3a/`. Specyfikacja: `docs/prompts/h3a-notebook-prompt.md`; decyzje: `docs/h3a/decision-log.md`. Stan repo: `main` zawiera już audyt H1, walidację tagów i H1 na kontrakcie danych v1.

Przeczytaj najpierw: oba dokumenty powyżej (szczególnie **sekcje 6 i 7 promptu**: fallbacki i **regułę etykiet ustaloną przed wynikami**), `docs/prompts/m1-generation-plan.md` (D6–D18), `rentfriends_hipotezy_karta_eksploracji.md` (H5, G1–G18), `STYLEGUIDE.md`, `docs/h1/h1-summary.md`.

**Traktuj każde twierdzenie z audytu jako hipotezę do sprawdzenia w kodzie i danych.** Jeśli się nie potwierdza, napisz to w changelogu.

## Zasady nadrzędne

1. **Ten prompt jest wyraźną prośbą o commity** na gałęzi `fix/h3a-audit` (od aktualnego `main`; jeśli taka gałąź istnieje, użyj `fix/h3a-audit-2`). Małe opisowe commity (jeden krok = jeden commit), bez squashowania; testy i `ruff` przed commitem. Nie commituj niczego z `data/` ani `data/interim/`. Nie dotykaj `uv.lock` i `pyproject.toml`.
2. **Środowisko:** wyłącznie `uv run --frozen`, nigdy `uv run --active`; **żadnych `pkill`/`killall`** (procesy własne zatrzymuj po PID); nic poza katalogiem repo. R (lme4) dozwolone.
3. **Najpierw odtwórz liczby** (po zaokrągleniu do podanej precyzji): M2 OR 1,130 [1,044; 1,222]; M3 OR 1,189 [1,070; 1,320]; efekt krańcowy 1,90 p.p.; M6 ΔAUC = 0,00343; lejek 95 144 → 94 295 → 93 717. Rozbieżność → zatrzymaj się, opisz w `docs/h3a/open-questions.md`.
4. **Nie zmieniaj retroaktywnie reguły etykiet** z sekcji 7 promptu. Jeśli uznasz ją za wadliwą, zostaw oryginalną etykietę, dodaj sekcję „ocena post hoc" i nowy wpis w `decision-log.md` (z datą, uzasadnieniem, oznaczeniem `post hoc (audyt)`).
5. Wnioski wynikają z liczb; nie dobieraj specyfikacji pod wynik. Każdą zmianę oznacz `pre-rejestrowana` albo `post hoc (audyt)`.
6. **Prywatność:** tylko agregaty (komórki < 5 tłumione); tekst bio, `user_key` i wiersze tabel nigdzie nie są wyświetlane ani zapisywane; żadnych zewnętrznych API.
7. Nie modyfikuj `rentfriends.h1`, `h2`, `graph`, `h3b`. Ciężkie obliczenia (GLMM, bootstrap) cache'uj w `data/interim/h3a/` (poza gitem; klucz = hasz danych); po zmianie kodu usuń odpowiedni plik.
8. Niejednoznaczne decyzje: `docs/h3a/open-questions.md`, wariant konserwatywny z adnotacją.

**Poziomy priorytetu (czas jest ograniczony):** **P1** = Z1, Z2, Z7; **P2** = Z3, Z4, Z5; **P3** = Z6, Z8. Jeśli czas lub zasoby się kończą, zatrzymaj się po P1+P2, zapisz niewykonane P3 w `open-questions.md` i dokończ dokumentację. (Audyt danych osobowych G12 robi strumień H3b; tu go nie dublujemy.)

## Zadania

**Z1 (P1). Etykieta względem reguły.** M2: OR 1,130, CI 95% [1,044; 1,222]; margines praktycznego zera |log OR| ≤ 0,10, czyli OR ≤ 1,105. Dolny kraniec CI (OR 1,044) leży **wewnątrz** marginesu. Zreprodukuj obliczenie etykiety krok po kroku według sekcji 7 promptu i wypisz tabelę: oszacowanie, CI 95% i 90%, margines, wynik każdego warunku reguły, etykieta. Odpowiedz wprost: czy etykieta „potwierdzony" wynika z reguły, czy to błąd implementacji? Jeśli reguła i kod się rozmijają, **nie zmieniaj etykiety w kodzie**: opisz rozbieżność w `open-questions.md` i w summary jako flagę.

**Z2 (P1). M1 (GLMM): lme4 jako raportowany estymator.** GPBoost zbiegł się w 3/4 prób, ale nie policzył SE (Hessian niedodatnio określony); decyzja z 20.10 wskazuje GLMM z crossed random intercepts jako estymator główny. Zrób: (a) pełny wynik lme4 dla `has_bio` (β, SE, OR, CI 95% i 90%, p; metoda CI: Wald lub profil), wariancje efektów losowych, informacja o singularności i zbieżności; (b) tabela M1(lme4) / M1(GPBoost, tylko punkt) / M2 / M3; (c) wpis `post hoc (audyt)` w `decision-log.md`: lme4 jako raportowany M1, bo GPBoost nie dał SE; (d) w summary rozdziel etykietę wg oryginalnej reguły i wynik lme4. Wyjaśnij też niespójność „lme4: nie uruchomiony" i „lme4: potwierdzony" w obecnym summary.

**Z3 (P2). Heterogeniczność wg płci nadawcy.** S8: interakcja `has_bio × sender_sex` (Wald χ² = 7,82, df = 2, p = 0,020; współczynnik dla M −0,184). Dodaj do głównej tabeli OR `has_bio` osobno dla nadawców F, M, O z CI, jako analizę eksploracyjną (bez nowej hipotezy i bez korekty wielokrotności post hoc; opisz zastrzeżenie).

**Z4 (P2). As-of i stabilność bio.** S2a (tylko `prior_version`) daje M2 OR 1,064 [0,972; 1,165] („nierozstrzygający"); nie wiadomo, czy to utrata mocy (47 373 swipe'ów), czy błąd datowania. Błąd as-of dotyczy `has_bio` tylko, gdy bio odbiorcy zmieniało się w historii. Dodaj scenariusz **odbiorcy ze stałym bio w całej historii** (zweryfikuj liczbę: 291 z 1359 odbiorców ma zmianę tekstu, oczekiwane ok. 1068 bez zmian): M2, M3 i lme4. Dodatkowo scenariusz bez odbiorców ze zmianą statusu pusty↔niepusty (128). Opisz razem z S2a, co mówią o odporności.

**Z5 (P2). Identyfikacja i kontrola aktywności.** M4 (wewnątrz odbiorcy) niewykonalny (17 < 30), więc efekt `has_bio` wynika wyłącznie z różnic między odbiorcami; dopisz to jawnie do ograniczeń. Wrażliwość z kontrolami aktywności odbiorcy: `profile_completeness` (już jest), liczba swipe'ów odbiorcy jako nadawcy (proxy aktywności; zaznacz, że potencjalnie endogeniczne). Dodatkowo wrażliwość z **wiekiem jak w H1** (`same_band`, `age_band_diff_abs`, `age_band_diff`; obecnie jest tylko `age_band_diff` ze znakiem): czy OR `has_bio` się zmienia. Sprawdź też, czy `tag_count_receiver`, `tag_zero`, `tag_cap` pochodzą z kolumn zależnych od słownika tagów (po walidacji tagów zmienił się zbiór zainteresowań); jeśli tak, przelicz na kontrakcie v1 (`docs/data-contract-v1.md`, tylko do odczytu) i raportuj różnicę, jeśli nie, napisz, że zmiennych słownik nie dotyczy.

**Z6 (P3). Metryki.** AUC-PR z CI dla M6 (bootstrap po nadawcach, jak dla pozostałych). Zaznacz, że M6 jest opisowy, a wnioskowanie opiera się na regule z sekcji 7.

**Z7 (P1). Summary i wniosek.** Zaktualizuj `write_summary` i sekcję końcową: werdykt (oryginalna reguła), wynik lme4, M2/M3, interakcja z płcią, scenariusze z Z4, ograniczenie z Z5, flaga z Z1. Dodaj wielkości efektów w jednostkach zrozumiałych dla laika: efekt krańcowy w p.p. (z CI) i OR (zaznacz estymator). Język bez przyczynowości; wynik dotyczy związku uwarunkowanego ekspozycją (G1), match ≠ najem. Zaznacz, że efekt jest niewielki i bliski minimalnemu wykrywalnemu (MDE OR ≈ 1,12), więc oszacowanie jest narażone na zawyżenie (przekleństwo zwycięzcy).

**Z8 (P3). Zmienne jakości z karty (tylko opisowo).** Liczba emoji, liczba znaków `?`, język (lokalnie, offline, bez wyświetlania tekstu). Model wtórny w stylu M5 **bez werdyktu**. Jeśli nie da się lokalnie bez ryzyka dla prywatności, zapisz jako otwarte.

## Artefakty

1. Zaktualizowany kod `src/rentfriends/h3a/`, testy (scenariusz stałego bio, AUC-PR z bootstrapem, reguła etykiety) i notebook z wynikami (poziom 3; od zera; ziarno bez zmian).
2. `docs/h3a/audit-fixes-2026-11-09.md`: tabela *problem → ustalenie → zmiana → liczby przed → po → pre-rejestrowane/post hoc*; sekcja „ujawnienie użycia AI" z incydentami środowiskowymi.
3. Zaktualizowane `docs/h3a/decision-log.md` (wpisy z datą) i `docs/h3a/open-questions.md`.


## Kryteria akceptacji

- Liczby sprzed zmian odtworzone; każda zmiana wyniku wyjaśniona zmianą kodu.
- Reguła etykiet niezmieniona; ewentualna rozbieżność opisana (Z1).
- lme4 uruchomiony i raportowany z SE/CI; niespójność w summary wyjaśniona (Z2).
- Dla każdego raportowanego OR podany estymator.
- Brak treści bio, `user_key` i wierszy tabel; brak zmian w `uv.lock`; brak `uv run --active` i `pkill`.
