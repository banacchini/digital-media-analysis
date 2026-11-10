# H3a (RentFriends, AMC): notatka zbiorcza o badaniach, wynikach i uwagach

**Przeznaczenie:** wejście do sesji agregującej wyniki wszystkich hipotez i wybierającej treść preprintu (≤ 8 stron, 40% oceny) oraz plakatu (20%).
**Stan:** po audycie z 2026-11-09/10, gałąź `fix/h3a-audit`. Nie ma czasu na nowe przeliczenia, więc wszystko poniżej to stan zamrożony.
**Dane w notatce:** wyłącznie agregaty. Nie ma tu `bio`, `user_key` ani tabel wierszowych (G12).

**Konwencja:** *Fakt* = liczba lub zapis z załączników (`H3a-rendered`, `decision-log`, `audit-fixes`, `open-questions`). *Ocena* = wniosek krytycznego przeglądu, do weryfikacji przez autora.

---

## 0. Hipoteza, reguła i estymatory

- **H3a:** staranność bio odbiorcy (niepuste bio, długość) wiąże się z prawym swipe'em. Pre-rejestrowana, reguła etykiet ustalona przed wynikami.
- **Margines praktycznego zera:** |log OR| ≤ 0,10, czyli OR 0,905–1,105 (ok. 1,6 p.p. przy bazie ok. 20%).
- **Etykiety:** „potwierdzony" = dolna granica 95% CI > 0 (`sig_pos`). Równoważność zeru (`equiv`) = 90% CI mieści się w marginesie. Poza tym „nierozstrzygający" i „brak oszacowania". Pełnej tabeli reguły nie widziałem (jest w `docs/prompts/h3a-notebook-prompt.md`, sekcja 7).
- **Estymatory:**
  - **M1:** GLMM ze skrzyżowanymi losowymi wyrazami wolnymi nadawcy i odbiorcy, estymator główny wg D18. Raportowany jest lme4; GPBoost dał tylko punkt.
  - **M2:** pooled logit, klastrowanie dwukierunkowe (własna implementacja CGM, zweryfikowana ze `statsmodels`). Baza reguły werdyktu.
  - **M3:** logit z efektami stałymi nadawcy, SE klastrowane po odbiorcy. Poza regułą werdyktu.
- **Granice:** G1 (ekspozycję wyznacza feed o nieznanym działaniu, więc to związek, nie wpływ); prawy swipe ≠ decyzja o najmie; H3a mierzy „że" bio jest i jego długość, a **treść** bio bada H3b (lokalnie, G12).

---

## 1. Dane i próba (sekcja 1)

- **Intencja:** zbudować próbę z wersją profilu widzianą w dniu swipe'a (reguła as-of, D7) i sprawdzić zgodność z kartą eksploracji M1.
- **Fakt:**
  - Lejek: 95 144 → 94 295 (bez Hyderabad, 45 kont, 849 swipe'ów) → **93 717** (complete-case). W próbie głównej 1538 nadawców, 1359 odbiorców, 19 325 prawych.
  - Zgodność z kartą M1: odchylenia ≤ 0,81%, żadna flaga > 1%.
  - Surowe odsetki prawych: karta 21,5% (z bio) vs 19,2% (bez), czyli ok. 2,3 p.p.; wg as-of 21,42% vs 19,36%, czyli ok. 2,1 p.p. (to dane nieskorygowane).
  - Puste bio w 45% ekspozycji. Mediana długości niepustego bio 95 znaków (IQR 50–161).
  - Rozbieżność `bio_length` względem tekstu: 2,0% snapshotów, 2,6% swipe'ów (G18).
- **Uwaga:** czas jest znany tylko w dniach. Swipe'y z dnia zmiany dostają wersję sprzed zmiany. Dla nadawców 44 086 swipe'ów ma `first_version`, a ten kosz pokrywa się z „dniem założenia konta" (nierozróżnialne po stronie nadawcy).

## 2. Sanity check GLMM na symulacji (sekcja 3)

- **Intencja:** sprawdzić, czy estymator odtwarza znane parametry na prawdziwym designie (β = 0,15; σ²_nadawca = 1,5; σ²_odbiorca = 0,5; 20 powtórzeń).
- **Fakt:** SE dostępne tylko w 12 z 20 fitów. β średnio 0,159 (obciążenie 0,0095). SD empiryczne 0,0524 vs średni SE 0,0452. Pokrycie 95% CI 0,92. Wariancje odtworzone (1,46/1,50 i 0,50/0,50).
- **Ocena:** punktowo estymator jest poprawny, ale SE jest ok. 14% za małe. Pokrycie z 20 powtórzeń jest bardzo niepewne. Fity bez SE wypadają (selekcja). Test dotyczył GPBoost, a wnioskowanie opiera się dziś na lme4 (brak analogicznej walidacji). To łatwy zarzut w turnieju.

## 3. Wynik główny (sekcja 4; Z1, Z2)

- **Intencja:** odpowiedzieć na pytanie H3a regułą ustaloną z góry.
- **Fakt:**

| Model | OR (95% CI) | 90% CI | p | Etykieta |
|---|---|---|---|---|
| M1 lme4 (Wald) | 1,132 (1,028–1,247) | 1,044–1,228 | 0,0119 (LRT 0,009) | potwierdzony |
| M1 GPBoost | 1,139 (tylko punkt) | – | – | brak SE |
| M2 | 1,130 (1,044–1,222) | 1,058–1,207 | 0,0024 | potwierdzony |
| M3 | 1,189 (1,070–1,320) | 1,088–1,298 | 0,0013 | potwierdzony |

  - AME (M2): **1,90 p.p.** (95% CI 0,70–3,11), np. ok. 21,9% zamiast 20%.
  - MDE ≈ OR 1,12. Wariancje efektów losowych (lme4): nadawca 7,43, odbiorca 0,557; kod zbieżności 0, bez osobliwości.
  - M3 używa 76 665 obserwacji i 876 nadawców (662 miało zawsze tę samą odpowiedź).
  - Profil wiarygodności GPBoost: LRT χ² = 6,83, p = 0,0089; CI dla β 0,033–0,227 (OR 1,03–1,25).
- **Interpretacja (Fakt wg Z1):** etykieta wynika z reguły, nie z błędu implementacji. `equiv` fałszywe (górna granica 90% CI 1,207 > 1,105), `sig_pos` prawdziwe. „Potwierdzony" znaczy tu „różny od zera", a nie „większy niż pomijalny". Dolna granica 95% CI (1,044) leży wewnątrz marginesu. Reguła nie zmieniona; w summary jest flaga.
- **Ocena:**
  - Oszacowanie leży tuż nad MDE, więc grozi przekleństwo zwycięzcy (zawyżenie).
  - Szkic obrony tłumaczy M2 1,13 vs M3 1,19 różnymi estymandami (populacja vs w obrębie nadawcy). Ale lme4 jest warunkowy względem nadawcy i daje 1,13 (jak M2), więc to tłumaczenie jest nieprzetestowane. Część różnicy może wynikać z innej podpróby M3.
  - Adnotacja „fallback, bez kontroli popularności" jest po lme4 merytorycznie przestarzała; decyzja o brzmieniu czeka na autora.

## 4. M5: długość bio (sekcja 5; bez werdyktu)

- **Fakt:** M2: OR na podwojenie długości 1,031 (1,004–1,059); sufit 250 znaków 0,912 (0,689–1,207). GPBoost 1,092 bez CI. Po dodaniu zmiennych jakości (Z8) OR długości spada do 1,033 (0,975–1,093).
- **Ocena:** efekt długości jest znikomy i niestabilny. Główna część związku to sam fakt posiadania bio. Zapis „dłuższe bio zwiększa szansę" byłby zbyt mocny.

## 5. M6: przyrost predykcyjny (sekcja 6, Z6; opisowo)

- **Fakt:** ΔAUC = 0,00343 (0,0019–0,0050) przy AUC bazowym 0,633. ΔlogLoss = −0,00025 (−0,00051 do −0,000004). ΔAUC-PR = 0,0025 (0,0006–0,0041); AUC-PR 0,289 → 0,292, prewalencja 0,206. Walidacja krzyżowa z grupowaniem po nadawcach, bootstrap po nadawcach (B = 1000).
- **Ocena:** przyrost jest statystycznie niezerowy, ale praktycznie pomijalny. Bio prawie nie poprawia przewidywania, co zgadza się z małym efektem. Nie wchodzi do reguły.

## 6. M4: analiza w obrębie odbiorcy (sekcja 7)

- **Intencja:** jedyna próba odcięcia różnic między odbiorcami (porównanie przed/po zmianie bio).
- **Fakt:** 1359 odbiorców → 291 ze zmianą tekstu → 128 ze zmianą pusty↔niepusty → **17** z ≥ 5 swipe'ami po każdej stronie (próg 30). Wariant „czysty": 9. Bramka nie przechodzi, więc M4 nie jest estymowane.
- **Interpretacja:** poprawnie uzasadniony wynik „niemożliwe do zmierzenia tym projektem". Efekt wynika wyłącznie z różnic **między** odbiorcami.
- **Ocena:** największa luka identyfikacyjna. Związek może odzwierciedlać jakość lub aktywność profilu.

## 7. Analizy wrażliwości S1–S8 (sekcje 8–9)

Definicje znane z załączników: S1 = nadawcy z ≥ 10 swipe'ami i odsetkiem prawych w (0,1); S2a = tylko swipe'y z `prior_version` po obu stronach; S7 = rozszerzone pola stylu życia (bez `profile_completeness`); S8 = płeć nadawcy. Definicji S2b, S3, S4, S5, S6 nie mam (są w prompcie źródłowym); wg decision-log S6 dotyczy prowizorycznej liczby tagów.

- **Fakt (OR M2 / M3):** S1 1,138 / 1,190; **S2a 1,064 (0,972–1,165, nierozstrzygający) / 1,174 (potwierdzony)**; S2b 1,127 / 1,172; S3 1,128 / 1,187; S4 1,130 / 1,188; S5 1,135 / 1,216; S6 1,130 / 1,189; S7 1,123 / brak (M3 nie zbiega, quasi-separacja). M1 GPBoost nigdy nie miał SE.
- **S8:** test interakcji `has_bio × płeć nadawcy` χ² = 7,82, df = 2, p = 0,020 (współczynnik dla M: −0,184). Interakcja była zaplanowana.
- **Interpretacja:** wynik główny jest stabilny w M2 w 7 z 8 specyfikacji; wyjątkiem jest S2a.
- **Ocena:** wiele specyfikacji bez korekty wielokrotności. Flagi „różne etykiety między estymatorami" wynikały częściowo z porównania z „brak oszacowania" (naprawione w audycie: porównanie z M2).

## 8. Poziom 3 (D-H3a-28…35; post hoc, A1, A2, A5, B1, B2)

Poza zakresem tej notatki są A3, A4, B3 i figury C (brak `h3a-level3-prompt.md` i `summary_level3.md` w załącznikach; B3 miał w tym przebiegu `RUN_BOOTSTRAP = 0`).

- **A1:** cztery konfiguracje GPBoost dają β = 0,129–0,133 przy wariancji nadawcy 7,6–7,8 i odbiorcy 0,56. Oczekiwano β bliżej M3 (0,173), czego nie potwierdzono.
- **A2 (diagnoza S2a):** OR (M2) w `prior_version` 1,06 vs 1,21 w dopełnieniu (interakcja p = 0,081 w M2, 0,069 w M3). Wiek konta nadawcy: 1,22 / 1,06 / 1,10 (kosze 0 / 1–7 / ≥ 8 dni; interakcja p = 0,086). Wiek profilu odbiorcy: brak sygnału. Zapis w logu: zgodne z koncentracją efektu w swipe'ach z dnia założenia konta, ale żaden test nie przekracza 0,05.
- **A5:** M3 przeliczone na p.p. przy ryzyku bazowym z M2; pas ±1,5 p.p. na wykresach to wizualny odpowiednik marginesu.
- **B1/B2:** LRT i profil wiarygodności (patrz sekcja 3). lme4 spełnia regułę zgodności M1 = M2.
- Figury A, B, C (PNG/SVG, podpisy) są w `reports/h3a/export/`. Ich treści nie widziałem.

## 9. Audyt po wynikach (sekcja 12; wszystko `post hoc (audyt)`, reguła bez zmian)

**Z3: płeć nadawcy (eksploracyjnie, bez korekty wielokrotności).**
- Nadawcy F: M2 1,259 (1,133–1,399), lme4 1,253. Nadawcy M: M2 1,031 (0,937–1,134), lme4 1,069. Grupa O (28 nadawców, 855 swipe'ów): M2 1,268 (0,905–1,776), nie do wnioskowania, M3 bez oszacowania.
- Ocena: efekt koncentruje się wśród nadawców-kobiet, ale to eksploracja i nie jest ustaleniem.

**Z4: as-of i stabilność bio.**
- Odbiorcy ze stałym tekstem (1068 z 1359; 291 ze zmianą, 128 ze zmianą statusu): M2 1,132, M3 1,176, lme4 1,193. Bez zmiany statusu: M2 1,143, M3 1,202, lme4 1,233. S2a z lme4: 1,128 (1,002–1,269).
- Interpretacja audytu: błąd datowania nie tłumaczy wyniku głównego.
- Ocena: audyt nazywa S2a „utratą mocy". To tylko częściowo trafne, bo utrata mocy poszerza CI, ale nie obniża estymaty punktowej (1,064 vs ok. 1,13), a dopełnienie daje 1,21. Prawdopodobna jest heterogeneność lub szum składu próby. Odbiorcy ze stałym bio mogą być grupą selekcjonowaną.

**Z5: identyfikacja i kontrole (M2 / lme4).**
- Wiek jak w H1: 1,137 / 1,143. **Aktywność odbiorcy** (log(1 + wysłane swipe'y)): 1,097 / **1,093 (0,992–1,205)**. Wiek + aktywność: 1,106 / 1,105 (1,002–1,218). Słownik tagów v1: 1,130 / 1,132. Zmienne zależne od słownika: `tag_count_receiver` (10,3% swipe'ów zmienia wartość), `tag_cap` (6307 wierszy).
- Interpretacja: po kontroli aktywności OR spada do ok. 1,10, a przy lme4 CI obejmuje 1, więc część związku może wynikać z ogólnej aktywności profilu.
- Ocena: aktywność jest potencjalnie endogeniczna (aktywni częściej piszą bio), więc kontrola jest sporna w obie strony. Przy tej kontroli lme4 daje etykietę „nierozstrzygający" wg oryginalnej reguły. To jeden z najsilniejszych punktów do obrony.

**Z8: jakość bio (opisowo, bez werdyktu; 51 555 swipe'ów z bio, 768 odbiorców).**
- Emoji w 18,3% swipe'ów (prawe: 24,3% z emoji vs 21,0% bez), `?` w 0,16%, język pl 84,4%, en 5,5%, inny 10,1% (heurystyka stop-słów, **nieprzetestowana**).
- Po dodaniu zmiennych jakości OR długości spada z 1,045 (1,006–1,086) do 1,033 (0,975–1,093). Emoji 1,058 (0,933–1,198), `?` 1,307 (0,452–3,774, nie do wnioskowania), pl 1,051, en 0,900.
- Ocena: żadna zmienna jakości nie jest wyraźna. Treść bio należy do H3b.

**Z6/Z7:** AUC-PR (patrz sekcja 5); summary uzupełnione o p.p., flagi i zastrzeżenie MDE/winner's curse.

---

## 10. Co wolno twierdzić (propozycje do preprintu)

- **Bezpieczne sformułowanie:** „Obecność bio odbiorcy wiąże się z niewielkim dodatnim wzrostem szansy na prawy swipe (ok. 1,9 p.p.; OR ok. 1,13). Związek jest niezerowy, lecz jego wielkość jest niepewna względem marginesu praktycznego zera. Po kontroli aktywności odbiorcy maleje do OR ok. 1,10. To związek warunkowy na ekspozycji przez feed, nie efekt przyczynowy. Prawy swipe nie jest decyzją o najmie."
- **Czego nie twierdzić:** że bio *powoduje* prawe swipe'y; że dłuższe bio pomaga; że efekt jest praktycznie istotny; że efekt dotyczy tylko kobiet (Z3); że lme4 i M2 są niezależnymi potwierdzeniami (zbliżona konstrukcja); że S2a to na pewno utrata mocy.
- **Plakat:** jedno zdanie dla laika, „czego to NIE znaczy" i efekt w p.p. (ok. 1,9 p.p.). Niepewność widoczna na wykresie (pas ±1,5 p.p.).

## 11. Propozycja doboru treści (ocena do dyskusji)

| Element | Rekomendacja |
|---|---|
| Wynik główny (M1 lme4, M2, M3 + AME w p.p.) | Rdzeń preprintu i plakatu |
| Reguła etykiet i flaga Z1 | Preprint (jawnie, jako wynik reguły z ograniczeniem) |
| Odporność S1–S7, Z4, Z5 | Jedna zbiorcza tabela/wykres typu forest; S2a i aktywność opisać wprost |
| M4 niewykonalny | Preprint: jako poprawny wynik negatywny i jawne ograniczenie identyfikacji |
| M6, M5 | Jedno zdanie lub dodatek (przyrost predykcyjny pomijalny, długość znikoma) |
| Z3 (płeć), Z8 | Dodatek, jako eksploracyjne, bez korekty wielokrotności |
| Szczegóły techniczne GPBoost, sanity check, cache | Dodatek lub repozytorium |

Kryteria kursu pasujące do tej hipotezy (preprint): rozróżnienie korelacji od przyczynowości, niepewność i analizy odporności, jawne ograniczenia, jawne ujawnienie użycia AI. Wynik negatywny lub nierozstrzygający jest pełnoprawny.

## 12. Najsilniejsze zarzuty w turnieju red teamingu (ocena, kolejność ważności)

1. **Brak identyfikacji wewnątrz odbiorcy** (M4: 17 < 30), więc konfundowanie jakością/aktywnością profilu. Obrona: jawne ograniczenie, kontrole wieku i aktywności. Brak: żadnego dowodu na przyczynowość.
2. **Kontrola aktywności obniża OR do ok. 1,10, a przy lme4 CI obejmuje 1** (kandydat na zarzut o wadze > 1). Obrona: kontrola potencjalnie endogeniczna, wiek+aktywność z lme4 nadal 1,105 (1,002–1,218).
3. **Dolna granica 95% CI w marginesie i efekt przy MDE** (przekleństwo zwycięzcy). Obrona: jawna flaga, AME w p.p., język „wielkość niepewna".
4. **S2a:** estymata punktowa spada do 1,064, a interpretacja „utrata mocy" jej nie tłumaczy. Obrona: M3 i lme4 w S2a zgodne z wynikiem głównym; test interakcji p ≈ 0,07–0,09.
5. **Walidacja SE:** SE w sanity checku ok. 14% za małe, tylko 12/20 fitów, a lme4 bez własnej walidacji. Dodatkowo M2 vs M3 (1,13 vs 1,19) bez przetestowanego wyjaśnienia.

## 13. Otwarte decyzje autora i braki

- Czy w preprincie pisać „związek niezerowy, wielkość nierozstrzygnięta względem marginesu" (wariant konserwatywny już przyjęty w summary).
- Brzmienie etykiety końcowej po lme4 (adnotacja „fallback" nieaktualna merytorycznie, D-H3a-33).
- Decyzja z `open-questions` 2: odtworzenie liczb bazowych pominięte na polecenie; liczby M2/M3/lejka pochodzą z `results.json` i zgadzają się z `audit_results.json`. GLMM GPBoost nie był uruchamiany ponownie.
- Brak w zestawie: wynik `git log` dla `docs/prompts/h3a-notebook-prompt.md` i `docs/h3a/decision-log.md` (dowód, że reguła powstała przed wynikami); prompt źródłowy (definicje S2b, S3–S6, tabela reguły); `summary_level3.md` (A3, A4, B3); treść figur A–C.
- Sprawdzenia, których nie wykonano: wynik `pytest -k h3a`, brak `bio`/`user_key` w wynikach (zakładane na podstawie opisu), profil CI dla lme4 (policzono Wald + LRT).
- Ujawnienie AI (do preprintu): Claude Code napisał moduły `h3a/audit.py`, `audit_plots.py`, rozszerzenia `Spec` i `summary.py`, testy i dokumentację. Obliczenia lokalnie (lme4 w R, bez zewnętrznych API). Incydenty: odrzucony hook ruff (UP038); obliczenia uruchomione przed zatwierdzeniem commitu (kod logicznie identyczny); przerwane oczekiwanie bez `pkill`; nie używano `uv run --active`. Interpretację musi zweryfikować autor.
- Prowadzący ocenia także logi sesji agentów i commity, więc pliki `decision-log.md` i `audit-fixes-2026-11-09.md` warto zachować jako dokumentację pracy.

## 14. Źródła tej notatki

`H3a-rendered.md` (notebook, sekcje 1–13), `decision-log.md` (D-H3a-1…38), `audit-fixes-2026-11-09.md`, `open-questions.md`, prompt wstępny (Claude Desktop), reguły kursu AMC.
