# Do weryfikacji przez człowieka (HUMAN_REVIEW)

Każda pozycja to miejsce, w którym interpretacja pochodzi z notatek lub poprzednich agentów i **nie była zweryfikowana przez człowieka**. W `main.tex` oznaczone komentarzem `% TODO-human:`. Zespół musi umieć odpowiedzieć na podane pytanie na obronie.

| # | Miejsce w tekście | Źródło interpretacji | Pytanie, na które trzeba umieć odpowiedzieć |
|---|---|---|---|
| 1 | Metody: estymator główny pooled | notatka H2 (Q2, D18), decyzja po wyniku | Dlaczego pooled, a nie GLMM jako estymator główny, skoro D18 wskazywał GLMM? Jak uzasadnić wybór bez odwoływania się do wyniku? |
| 2 | Metody/T2: jeden recenzent tagów | `decisions.md`, notatka H1 | Kto był recenzentem, ile widział z propozycji agenta, dlaczego przedział κ jest 90%, co oznacza κ względem poprawności kategorii? |
| 3 | Wyniki grafu (a): M4 wycofany; M1–M3 jako „skłonności węzłów” | notatka grafu, `numbers.json` | Czy M4 to błąd czy fallback? Dlaczego M1 jest sensownym punktem odniesienia i co jeszcze mogłoby tłumaczyć poprawę po M1 (interakcje cech, feed)? |
| 4 | Wyniki grafu (b): nadwyżka matchy | notatka grafu | Jak sprawdzić kalibrację p̂ w uniwersum par? Co dzieje się z ilorazem 1,41, gdy p̂ zaniżone o ok. 19%? Czy node bootstrap ponownie dopasowuje modele? |
| 5 | Wyniki grafu (c): „błąd w mapowaniu indeksów” | `GAPS.md` #2 | Czy błąd w kodzie (`hierarchy.py`, `reciprocity.py`) został potwierdzony, czy tylko podejrzewany? |
| 6 | H2: macierz płci i luki | notatka H2 (B0, B1) | Dlaczego nie podajemy rozbicia na „popularność profili” i „własną płeć”? Jakie założenie (symetria) jest potrzebne i dlaczego jest nietestowalne? Co daje różnica luk w p.p. bez CI? |
| 7 | H2: kierunek wieku („niższa stawka dla starszego odbiorcy”) | notatki H1 i H2 | Jaki mechanizm mógłby to tłumaczyć i dlaczego go nie twierdzimy? Co znaczy sufit 18–20? Dlaczego to nie niezależna replikacja H1? |
| 8 | H2: GLMM jako skala warunkowa | notatka H2 (B3), notebook | Dlaczego OR z GLMM są dalej od 1 niż pooled i dlaczego nie wolno ich mieszać? |
| 9 | H1: słownik tagów (S vs Z nierozstrzygnięte) | notatka H1 (H1-17–19), `impact.md` | Które decyzje o tagach przesuwają wynik (cooking, scalenia) i czy zostały podjęte po obejrzeniu wyników? |
| 10 | H1: ΔLL jako miara | notatka H1 | Dlaczego ΔLL zawyża dowód i dlaczego opieramy się na CI różnic, tasowaniu i CV? Co znaczy „kryterium spełnione w kierunku przeciwnym”? |
| 11 | H3a: M2 vs M3 (1,13 vs 1,19) | notatka H3a (ocena) | Dlaczego estymaty się różnią? Tłumaczenie „populacja vs obręb nadawcy” jest nieprzetestowane, bo lme4 (warunkowy) zgadza się z M2. |
| 12 | H3a: etykieta „potwierdzony” | notatka H3a, `decision-log` D-H3a-33 | Co dokładnie znaczy „potwierdzony” w regule, dlaczego dolna granica CI leży w marginesie i jak to opisać? |
| 13 | H3a: S2a i kontrola aktywności | notatka H3a, Z4–Z5 | Dlaczego estymata spada w S2a, skoro „utrata mocy” nie obniża estymaty punktowej? Czy aktywność jest zakłócaczem czy mediatorem? |
| 14 | H3a: S8 (płeć nadawcy) | `decision-log` D-H3a-19, prompt H3a | Czy S8 jest naprawdę pre-rejestrowane (data commita vs moment napisania; szczegóły testu ustalił agent)? Jak uzasadnić „eksploracyjnie” przy p = 0,02 bez korekty wielokrotności? |
| 15 | H3a: M4 niewykonalny, brak identyfikacji w obrębie odbiorcy | notatka H3a | Co by trzeba było mieć (zmiany bio w czasie, więcej odbiorców), żeby odciąć jakość profilu? |
| 16 | H3a: walidacja SE (symulacja GPBoost) | notatka H3a | Dlaczego wnioskowanie opiera się na lme4, który nie miał własnej walidacji? |
| 17 | Dane: udział swipe'ów na profile 18–20 (zamiast „65% profili”) | rejestr `d-share-1820` | Czy podać udział profili (G13) czy swipe'ów? Jak to policzono (suma n z macierzy 4×4)? |
| 18 | Dane: wersja grafu v0 | `DISCREPANCIES` D-06 | Na jakim pliku liczono graf, skoro hasz `1f0bb5b1…` nie pasuje do v0 ani v1? |
| 19 | Dane: 482/7 715 vs 487/7 790 | `DISCREPANCIES` D-05 | Skąd różnica względem karty M1? |
| 20 | Ujawnienie AI: „zweryfikowano wyłącznie walidację tagów” | notatki H1–H3a (pola „review człowieka” puste) | Co faktycznie zweryfikowali ludzie w kodzie i interpretacjach? Zespół musi to zaktualizować przed złożeniem. |
