# H2 (demografia: płeć i wiek): notatka agregacyjna po audycie 2026-11-10

Projekt: RentFriends, kurs AMC (PWr). Notatka do sesji, która zbiera wyniki wszystkich hipotez i pomaga wybrać treść preprintu i plakatu.
Stan: poprawki H2 wykonane przez agenta Claude Code (gałąź `fix/h2-audit`, prompt `fix-h2-prompt-v2`), przegląd merytoryczny wykonany w rozmowie z Claude.

## 0. Jak czytać tę notatkę

- Liczby pochodzą z: `h2-summary.md`, `audit-fixes-2026-11-10.md`, `open-questions.md`, prompt Desktop (stan wyjściowy). Oznaczenie **[własne]** = rachunek lub hipoteza z rozmowy, **nie** z dokumentów repo; do weryfikacji.
- Prywatność (G12): notatka zawiera tylko agregaty. Brak `bio`, `user_key`, danych wierszowych.
- Zasady interpretacji obowiązujące dla całego H2:
  - **G1:** ekspozycję wyznacza feed o nieznanym działaniu; wyniki to zachowanie warunkowe na ekspozycji. Nie pisać „preferują/wybierają z powodu".
  - H2 jest **eksploracyjne** (macierz płci widziana przed hipotezą, D17). Nic nie jest konfirmacyjne.
  - Płeć `O` poza modelami (D8, G16). Próba wąska (65% profili 18–20, G6, G13). Prawy swipe ≠ decyzja o najmie (G9). As-of (D7): ok. 50% swipe'ów ma cechy z `first_version`.
  - OR z różnych estymatorów (pooled vs GLMM) to różne wielkości; zawsze podawać estymator.

## 1. Hipoteza i próba

- **H2 (karta M1, wersja D17):** płeć (i wiek) nadawcy i odbiorcy wpływają na prawy swipe. Sformułowana jako oszacowanie wielkości efektu, nie test bramki.
- Jednostka: skierowany swipe A→B, wynik `y_right`. Płeć i wiek z wersji profilu z dnia swipe'a (D7), bez Hyderabadu (D10).
- Próby: 94 295 swipe'ów ogółem; model płci (bez `O`) 91 598; model wieku 93 717. Próba H1: 92 754.
- Estymatory:
  - **pooled** = regresja logistyczna, SE klastrowane po nadawcy i odbiorcy (OR populacyjne, „przeciętna para");
  - **GLMM** = crossed random intercepts nadawcy i odbiorcy (OR warunkowe, „ta sama para"), SE z `lme4::glmer` (nAGQ = 0) lub GPBoost, gdy zwrócił SE. Wariancja efektu nadawcy ≈ 7,5 (lme4) / 7,9 (GPBoost), SD ≈ 2,7 logitu, stąd GLMM znacznie dalej od 1.

## 2. Przeprowadzone badania

### B0. Punkt wyjścia: macierz stawek i OR „ta sama vs inna płeć" (bez zmian po audycie)

- **Co i dlaczego:** opis stawek prawych swipe'ów wg pary płci i OR osobno dla nadawców F i M. Baza dla pozostałych analiz.
- **Wyniki:** F→F 20,0% [17,4; 23,0], F→M 8,5% [6,2; 11,1], M→F 29,6% [24,8; 34,5], M→M 19,9% [16,2; 24,0] (bootstrap po nadawcach). OR (pooled) surowy: nadawcy F 2,645 [2,063; 3,390], M 0,602 [0,498; 0,729]; z kontrolami (wiek, miasto): 2,439 [1,909; 3,116] / 0,657 [0,541; 0,799].
- **Interpretacja:** profile kobiet dostają więcej prawych swipe'ów od obu grup nadawców: luka odbiorca F vs M = +11,5 p.p. u nadawców F (20,0 vs 8,5) i +9,7 p.p. u nadawców M (29,6 vs 19,9).
- **Uwagi:**
  - Status E2 „pre-rejestrowane" dotyczy specyfikacji, nie danych (macierz widziana przed H2). Opisać wprost.
  - Stawki ważone swipe'ami przy ogromnej wariancji nadawców; aktywni nadawcy mogą dominować.
  - **[własne]** Różnica luk w p.p. wynosi ok. 1,8 p.p. (11,5 vs 9,7), czyli na skali addytywnej interakcja jest bliska zeru, a na skali logitowej wynosi 1,59 (Z1). CI dla różnicy luk w p.p. nie istnieje w dokumentach.

### B1 (Z1). Dekompozycja „popularność profili kobiet" (`π`) vs „premia za własną płeć" (`h`)

- **Co i dlaczego:** stary notebook twierdził, że rozdzielenie nie jest możliwe. W tabeli 2×2 identyfikowany jest **jeden** kontrast: iloraz luk `exp(2h)`. `π` i `h` wymagają **założenia symetrii** (te same wartości dla obu płci nadawców), nietestowalnego (Q5). Dodano model `sender_F(±1) × receiver_F`, kodowania `refF`/`refM` dla CI luk, wariant z FE nadawcy, wersję z kontrolami.
- **Wyniki (OR, 95% CI):**

| wielkość | pooled | GLMM (lme4) |
|---|---|---|
| `exp(2h)` (bez założeń) | 1,59 [1,16; 2,18] | 1,93 [1,73; 2,16] |
| `π`, przy symetrii | 2,13 [1,81; 2,51] | 3,91 [3,47; 4,39] |
| `h`, przy symetrii | 1,26 [1,08; 1,48] | 1,39 [1,32; 1,47] |

  Z kontrolami (pooled): `π` 1,91 [1,63; 2,25], `h` 1,25 [1,07; 1,47]. Logi pierwotne: `π` = 0,757, `h` = 0,233 (logit). Rachunek orientacyjny z promptu (0,76 i 0,22) potwierdzony.
  Z1b (FE nadawcy, SE po odbiorcy): `receiver_F` OR 3,19 (log 1,159, SE 0,056); z interakcją: `receiver_F` 1,21 i `sender_F:receiver_F` 0,34 (log; SE 0,058 i 0,033). Kierunek zgodny z modelem głównym.
- **Interpretacja:** bezpieczne jest „luka odbiorca F vs M jest ok. 1,6× (OR) większa u nadawców F niż M". Rozbicie na `π` i `h` to etykieta przy założeniu symetrii; `h` jest znacznie słabszy niż `π`, a dolna granica pooled CI dla `h` bliska 1.
- **Uwagi / zagrożenia:**
  - **Zależność od skali:** „premia za własną płeć" istnieje na skali logitowej, a na skali p.p. luki są prawie równe. Przed użyciem terminu „premia" policzyć różnicę luk w p.p. z CI.
  - `h` to średnia po niejednorodnych nadawcach, nie „premia nadawcy" (część może szukać współlokatorów jednej płci).
  - `receiver_F` to zbiorcza cecha odbiorcy skorelowana z innymi (wiek, miasto, sposób prowadzenia profilu), nie czysta „popularność" (Q6).
  - **[własne]** Z FE nadawcy odczytuję `exp(2h)` ≈ 1,97 (h = 0,34 przy kodowaniu ±1); to odczyt z logów, niepotwierdzony w dokumentach, i różni się od pooled 1,59. Do weryfikacji.
  - GLMM ma za wąskie CI dla `h` (patrz B3). Całość Z1 jest post hoc.

### B2 (Z2, Z2b). Wiek: macierz, model, spójność z H1

- **Co i dlaczego:** wcześniej wiek był tylko kontrolą i cechą w CV. Dodano macierz pasm 4×4 oraz model z `same_band`, `age_band_diff_abs`, `age_band_diff` (specyfikacja z karty M1), parametryzacja `linear` i równoważna `dir` (ten sam log-likelihood). Wrażliwość: FE pasma nadawcy. `h1_bridge` zmienia jedną rzecz naraz, żeby wyjaśnić różnicę względem H1.
- **Wyniki:**
  - Nadawcy 18–20: to samo pasmo 20,5%; odbiorcy starsi o 1 / 2 / 3 pasma: 13,7% / 9,5% / 6,6%. (CI dla tych stawek nie ma w dokumentach.)
  - OR starszego odbiorcy na pasmo różnicy: pooled FE pasma 0,69 [0,61; 0,77]; pooled bez FE 0,58 [0,47; 0,72]; GLMM 0,49 [0,44; 0,53].
  - Młodszy odbiorca: pooled 0,96 [0,86; 1,07]; GLMM 0,92 [0,84; 1,01]. To samo pasmo: pooled 1,03 [0,90; 1,17]; GLMM 1,00 [0,89; 1,11].
  - Most do H1 (starszy o 1 / o 2+ / młodszy o 1): H1 0,62 [0,57; 0,68] / 0,36 [0,29; 0,43] / 0,97 [0,87; 1,09]; próba H2 0,62 / 0,35 / 0,97; + klastry nadawca i odbiorca 0,62 [0,55; 0,70] / 0,35 [0,29; 0,44] / 0,97 [0,86; 1,10]; + kontrole płci i miasta **0,67 [0,59; 0,74] / 0,41 [0,33; 0,50] / 0,92 [0,82; 1,04]**. Różnica wynika z kontroli, nie z próby (93 717 vs 92 754) ani z klastrowania.
- **Interpretacja:** niższa stawka prawych swipe'ów dla odbiorców starszych od nadawcy, rosnąca z różnicą pasm; brak wyraźnego efektu dla młodszych i dla tego samego pasma. To **kierunek (kara za starszego)**, nie „preferencja podobnego wieku".
- **Uwagi / zagrożenia:**
  - **Brak niezależnej replikacji H1:** ta sama dana w ~99%, inne kontrole. „Spójność z H1" = „ta sama próba, inne kontrole".
  - **Sufit/zdominowanie przez 18–20:** w paśmie 18–20 nie ma ujemnych różnic, a 65% profili to 18–20. Efekt to głównie nadawcy 18–20 patrzący na 21+. Brak interakcji różnicy pasm z pasmem nadawcy; przy FE pasma nadawcy względny i absolutny wiek odbiorcy są częściowo współliniowe. Wartości macierzy 4×4 nie ma w dokumentach, a podsumowanie opisuje tylko wiersz 18–20.
  - Rozbieżność drobna: H1 „o 2+" 0,36 vs 0,35 na próbie H2 (do wyjaśnienia, prawdopodobnie zaokrąglenie lub drobna różnica próby).
  - **[własne]** Logity stawek 18–20 dają spadek ok. 0,4–0,5 na pasmo (≈ liniowy), co uzasadnia model liniowy.
  - Język „kara" brzmi behawioralnie; w tekście: „niższa stawka prawych swipe'ów" (G1).
  - Spójność z H3a i M0/M1 w grafie (zasada 7) **nie została sprawdzona**.

### B3 (Z3). Estymatory: pooled vs GLMM

- **Co i dlaczego:** D18 wymaga GLMM, a notebook miał tylko pooled. Teraz każdy OR jest w dwóch wersjach (`h2_audit.estimate`: zawsze pooled i GLMM, pole `glmm_source`, `primary`). GPBoost zbiega, ale zwykle nie zwraca SE (jak D-H3a-26), więc SE z `lme4`.
- **Wyniki:** GLMM wszędzie dalej od 1 (np. `π` 2,13 vs 3,91; starszy o pasmo 0,69 vs 0,49). Tabela obok siebie w notebooku 6.1.
- **Interpretacja:** to dwie różne wielkości (populacyjna vs warunkowa na nadawcy i odbiorcy). Nie mieszać, podawać estymator przy każdym OR.
- **Uwagi / zagrożenia:**
  - **GLMM ma za wąskie CI dla efektów zależnych od nadawcy** (tylko losowe wyrazy wolne): `h` GLMM [1,32; 1,47] vs pooled [1,08; 1,48]. Dotyczy też E4 i E6. Wąskie CI GLMM nie powinny trafić do wniosku bez adnotacji. SE interakcji w modelu z FE nadawcy (0,033) też może być za wąskie (klastrowanie tylko po odbiorcy).
  - **Wybór estymatora głównego jest otwarty (Q2).** Zalecenie pooled padło po zobaczeniu wyników; jest merytorycznie obronne, ale reguła „bez doboru po wyniku" wymaga zapisania uzasadnienia a priori (pooled = konserwatywny przy braku losowych nachyleń; GLMM = skala warunkowa).
  - `nAGQ = 0` to nie pełny Laplace; zgodność lme4 z GPBoost nie jest niezależnym potwierdzeniem, jeśli oba mają podobne przybliżenie. Źródła GLMM mieszane (Q4).
  - **Incydent do ujawnienia:** zmiana źródła SE po zobaczeniu pierwszego wyniku (dodanie lme4, podniesienie `CODE_VERSION`, cache unieważniony); nie zmieniła specyfikacji ani punktowych wyników. Użycie lme4 jako źródła SE rozszerza jego rolę względem promptu; wymaga potwierdzenia Dominika (D-H3a-26).

### B4 (Z4). Przewidywanie poza próbą (CV)

- **Co i dlaczego:** dodano AUC-PR; drugi widok CV grupowany po odbiorcach (grupowanie tylko po nadawcach przecieka po stronie odbiorców); sparowany bootstrap po nadawcach (1000 powtórzeń, ten sam resampling dla obu modeli) zamiast odchylenia między foldami; blok `sex+age3` (z `age_band_diff_abs`, zgodny z H1) obok `sex+age`. Model null przewiduje jedną stałą (AUC = 0,5; AUC-PR = odsetek bazowy 0,21; log loss 0,5089). Pierwsza wersja kodu dawała AUC null 0,445 przez zbiorcze OOF z różnymi stałymi w foldach; błąd wykryty i naprawiony przed wynikami.
- **Wyniki:**
  - Nowy nadawca: AUC płeć 0,59 [0,56; 0,62]; płeć + wiek 0,63 [0,60; 0,66]; AUC-PR płeć + wiek 0,29 [0,25; 0,33] (baza 0,21).
  - Nowy odbiorca: AUC płeć 0,61 [0,59; 0,64]; płeć + wiek 0,64 [0,61; 0,67].
  - Wiek dodaje do samej płci (nowy nadawca / nowy odbiorca): Δ log loss −0,0045 [−0,0078; −0,0010] / −0,0058 [−0,0090; −0,0025]; ΔAUC +0,035 [0,018; 0,053] / +0,029 [0,016; 0,042]; ΔAUC-PR +0,033 [0,020; 0,048] (nowy nadawca). Stary blok `sex+age`: Δ log loss −0,0034 [−0,0066; −0,0003].
  - Stan sprzed audytu (średnia z foldów po nadawcach): AUC 0,603 (płeć) i 0,620 (płeć + wiek); Δ log loss −0,003 „w szumie".
- **Interpretacja:** demografia daje umiarkowaną, ale mierzalną moc predykcyjną (AUC ≈ 0,6–0,64); wiek dodaje niewiele, lecz ponad szum. Zmiana wniosku o wieku („w szumie" → „drobny, ale ponad szum") wynika ze zmiany sposobu liczenia niepewności, nie z innego bloku (stary blok też wychodzi poza szum).
- **Uwagi / zagrożenia:**
  - **Rozjazd agregacji AUC:** 0,603/0,620 (średnia z foldów) vs 0,59/0,63 (zbiorcze OOF), bez wyjaśnienia. Wkład wieku wynosi ok. 0,017 vs 0,035 zależnie od agregacji. Raportować obie albo uzasadnić wybór a priori. Zbiorcze OOF może mieć ten sam artefakt co null, słabszy.
  - Nagłówek „prawy swipe przewidują **głównie** para płci i wiek" jest przesadzony: H2 nie porównuje demografii z innymi predyktorami, a AUC 0,63–0,64 to nie dominacja. Zmienić na „są związane z".
  - Bootstrap po nadawcach przy foldach po odbiorcach: CI za wąskie (Q13); potrzebny dwukierunkowy bootstrap.
  - Wariancja nadawców jest tak duża, że poziom bazowy nowego nadawcy jest nieznany; ogranicza to AUC niezależnie od jakości cech.

### B5 (Z7 + infrastruktura). Dokumentacja i odtwarzalność

- Przepisana sekcja 7 notebooka i `docs/h2/h2-summary.md`: wynik Z1 z założeniem identyfikacyjnym, język korelacji, efekty w p.p. i OR z estymatorem, podział konfirmacyjne / pre-rejestrowane / post hoc, ograniczenia; usunięta „Czego nie oszacowaliśmy" dla wieku.
- Cache (`h2_cache.py`, `h2_figs.py`, `data/interim/h2/` poza gitem): pierwszy przebieg ok. 20 min, kolejne kilka sekund. `CODE_VERSION` trzeba podnosić ręcznie (Q14).
- **Uwagi:**
  - Wygenerowane przez AI (Claude Code, Sonnet 5.5): `h2_cache.py`, `h2_audit.py`, `h2_figs.py`, `tests/test_h2_audit.py`, komórki i tekst sekcji 7, dokumenty. **Niezweryfikowane przez człowieka:** interpretacja założenia identyfikacyjnego i sformułowania sekcji 7. Przed obroną musisz umieć je odtworzyć samodzielnie.
  - Kurs sprawdza logi sesji agentów i pangram: kluczowe fragmenty preprintu warto napisać własnymi słowami.
  - **Do zrobienia:** eksport pełnego logu sesji do `logs/ai/claude/dominik/` (zob. `logs/ai/README.md`) i wiersz w `docs/ai-disclosure.md` (roboczy dodany w commicie).

## 3. Status analiz (pre-rejestrowane / post hoc / eksploracyjne)

| Analiza | Status |
|---|---|
| Macierz stawek (E1) | eksploracyjne (widziana przed H2) |
| OR ta sama vs inna płeć wg płci nadawcy (E2) | specyfikacja pre-rejestrowana (karta M1); dane widziane |
| Dekompozycja Z1 (E3–E5), FE nadawcy, GLMM | post hoc (audyt) |
| Model wieku z `\|Δwiek\|` i `Δwiek` (E6, E7) | specyfikacja pre-rejestrowana; FE pasma, macierz, `dir` post hoc |
| Most do H1 (E8) | post hoc (audyt) |
| CV po nadawcach (E9) | eksploracyjne; foldy po nadawcach były w D18 |
| CV po odbiorcach, bootstrap różnic, AUC-PR, `sex+age3` (E10, E11) | post hoc (audyt) |
| 6 scenariuszy wrażliwości (notebook 6.2) | pre-rejestrowane, niezmienione |
| **Konfirmacyjne** | **nic** |

## 4. Czego nie zrobiono i skutek

- **Z5 (wrażliwość rozszerzona):** bez miasta „inne" (G6); tylko `both_prior_version`; kontrole z H1 (`lifestyle_agree_ratio`, `interests_idf_jaccard`, próba 92 754 vs 93 717); wpływ ok. 50% swipe'ów z `first_version`. **Skutek:** wpływ as-of (D7) ilościowo nieoszacowany (ograniczenie w sekcji 7, Q11). **[własne, hipoteza]** błędna klasyfikacja pasma wieku powinna osłabiać efekt w stronę zera, więc wiek raczej niedoszacowany; do sprawdzenia.
- **Z6 (`y_match`):** 7790 par, 487 matchy, model ≤ 8 zmiennych, 246 matchy z jednym swipe'em jako wrażliwość. Nie analizowane; prawy swipe ≠ decyzja o najmie (G9).
- **Zasada 3 (odtworzenie liczb sprzed zmian):** pominięta na polecenie. Agent twierdzi, że wartości z notebooka zgadzają się z promptem (macierz, OR, AUC 0,603/0,620), ale **bez formalnego testu regresji** (Q1).
- **Brak w załącznikach:** wynik `git log` dla notebooka i `src/rentfriends/h2*`, wynik `pytest -k h2`. Q12: 3 testy `tests/test_eda.py` kończą się `FileNotFoundError` (brak pliku metadanych w środowisku agenta; nie dotyczą H2).

## 5. Otwarte decyzje i problemy do rozstrzygnięcia

| # | Kwestia | Sugestia |
|---|---|---|
| 1 | Estymator główny (Q2) | Zapisać z góry: pooled główny (OR populacyjne, konserwatywne CI), GLMM jako skala warunkowa; uzasadnienie niezależne od wyniku |
| 2 | Interakcja na skali addytywnej | Policzyć różnicę luk w p.p. z CI (bootstrap po nadawcach); rozstrzyga, czy wolno pisać „premia za własną płeć" |
| 3 | Wiek: względny vs absolutny | Pełna macierz 4×4 i interakcja różnicy pasm z pasmem nadawcy; pokazać sufit 18–20 |
| 4 | Agregacja AUC | Raportować średnią z foldów i zbiorcze OOF obok siebie albo wybrać z góry |
| 5 | Losowe nachylenia w GLMM (Q3) | `(1 + receiver_F \| sender)` w lme4, jeśli czas pozwoli; inaczej opisać jako ograniczenie |
| 6 | Dwukierunkowy bootstrap w CV (Q13) | Jak wyżej |
| 7 | Nagłówek wniosku | „…są związane z…" zamiast „przewidują głównie" |
| 8 | Weryfikacja ręczna | Dominik odtwarza interpretację założenia identyfikacyjnego (obrona indywidualna) |

## 6. Rekomendacje: preprint i prezentacja

**Preprint (H2 ≈ 1 strona z ≤ 8):**
- Tekst główny: macierz płci 2×2 z CI; gradient wieku (nadawcy 18–20) plus OR na pasmo; `exp(2h)` = 1,59 [1,16; 2,18] jako jedyna liczba bez założeń, `π` i `h` tylko w jednym zdaniu „przy symetrii"; jedna tabela pooled vs GLMM dla 5–6 kluczowych OR; CV (AUC nowy nadawca / nowy odbiorca, jedno zdanie o wieku); tabela statusu; ograniczenia (G1, as-of, pominięte Z5/Z6, GLMM bez losowych nachyleń).
- Aneks: most do H1 (E8), FE nadawcy, AUC-PR, Δ log loss, blok `sex+age3`, null, cache.
- Nie umieszczać wąskiego CI GLMM dla `h` bez adnotacji.

**Wizualizacje:**
- A. **Wykres interakcji** (oś X: płeć nadawcy, Y: stawka %, dwie linie: odbiorca F i M, CI). Luki 11,5 i 9,7 p.p.; linie prawie równoległe w p.p., interakcja 1,59 na skali logitowej. Bez podpisu „premia" przed pkt 2 z tabeli decyzji.
- B. **Gradient wieku** (nadawcy 18–20: 20,5 → 13,7 → 9,5 → 6,6%) z CI z bootstrapu (do dopisania); oś młodszych oznaczona „brak danych (sufit 18–20)".
- C. **Forest plot OR** (oś log, linia na 1, pooled i GLMM): `exp(2h)`, `π`, `h`, starszy o pasmo, młodszy, to samo pasmo. Podpis: dwa estymatory = dwie różne wielkości.
- D. **Predykcja poza próbą:** punkty z CI, AUC płeć vs płeć + wiek, nowy nadawca / nowy odbiorca, linia 0,5. Na plakacie raczej liczba w ramce.
- Aneks: heatmapa 4×4 pasm wieku (maskować komórki n < 5; wartości trzeba wygenerować).

**Plakat (dla laika, z „czego to NIE znaczy"):**
1. „Profile kobiet są częściej przesuwane w prawo, zarówno przez kobiety, jak i przez mężczyzn." Nie znaczy: że ktoś „woli" kobiety (zachowanie wśród profili pokazanych przez feed, G1).
2. „Im starszy profil względem osoby swipe'ującej, tym rzadziej prawy swipe (20% → 7%)." Nie znaczy: że ludzie „wolą rówieśników" (młodszy odbiorca bez efektu; próba zdominowana przez 18–20).
3. „Płeć i wiek dają umiarkowaną trafność (AUC ≈ 0,6)." Nie znaczy: że demografia „wygrywa" (nie porównywano z innymi predyktorami).
- Nie wrzucać `π`/`h` na plakat; efekty w p.p. i OR zamiast ΔLL.

## 7. Co sprawdzić przy agregacji z innymi hipotezami

- **Spójność H1 ↔ H2 ↔ H3a ↔ graf (M0/M1):** efekt wieku (OR ≈ 0,6–0,7 na pasmo starszego) i para płci muszą dawać zgodne obrazy; rozbieżność to pierwsza rzecz do wyjaśnienia. W H2 sprawdzono tylko H1 (i to na prawie tej samej próbie).
- **Narracja „demografia wygrywa":** H2 jej nie wspiera; AUC ≈ 0,6–0,64 i brak porównania z innymi blokami predyktorów. Porównanie wymaga wyników H1/H3a/graf.
- **Wariancja nadawców (≈ 7,5–7,9) i G1** wracają w każdej hipotezie: ujednolicić sposób raportowania OR (estymator) i język (korelacja warunkowa na ekspozycji).
- **Turniej red teamingu: najmocniejsze zarzuty do H2 (moja ocena):**
  1. zależność „premii za własną płeć" od skali (p.p. vs logit) i założenie symetrii (Q5);
  2. `receiver_F` = popularność czy cecha odbiorcy (Q6), ekspozycja przez feed (G1);
  3. wiek: sufit 18–20, brak interakcji z pasmem nadawcy, as-of niezbadany (Z5);
  4. dobór estymatora po wyniku (zmiana źródła SE, wybór pooled po zobaczeniu CI);
  5. rozjazd agregacji AUC i zbyt wąskie CI (GLMM bez nachyleń, bootstrap po nadawcach przy foldach po odbiorcach).
