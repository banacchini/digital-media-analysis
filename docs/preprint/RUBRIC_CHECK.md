# Sprawdzenie szkicu względem kryteriów 4.3 (AMC-1)

Ocena autora szkicu (agent AI); zespół powinien ją zweryfikować. Stan: szkic `paper/preprint/main.pdf`, 7 stron (cel 6, limit 8), bibliografia wliczona.

| Kryterium | Ocena | Gdzie szkic jest słaby / czego brakuje |
|---|---|---|
| **Realizacja tematu** | dobra | Pytanie i teza są jawne, wyniki dotyczą tezy. Słabo: teza „demografia przewyższa deklarowane dopasowanie” opiera się na porównaniu bloków w H1 (ΔLL, AUC), a H2 sam nie porównuje demografii z innymi blokami; porównanie H1↔H2 jest na tych samych danych. Wynik „propensje dominują” pochodzi z grafu (wstępnego, v0). Wynik H3a jest słaby co do wielkości. |
| **Metodologia i walidacja** | średnia | Walidacja instrumentu AI jest (T2), ale jeden recenzent, nie w pełni ślepy, zadanie B poniżej reguły. Brak GLMM z losowymi nachyleniami, brak P2 i CI w grafie, M1 jako baseline „struktury”, kalibracja p̂ niesprawdzona, wersja danych grafu niezweryfikowana, symulacja SE tylko dla GPBoost. Brakuje spójnego porównania grafu z H1–H3a (różne protokoły i wersje danych). |
| **Wnioskowanie** | dobra, z ryzykiem | Język związkowy, G1, statusy w T3, wyniki negatywne opisane jako negatywne. Ryzyko: wiele specyfikacji bez korekty wielokrotności; S8 i „wydaje się silniejszy” mogą być czytane jako więcej niż eksploracja; różnica luk płci bez CI; wniosek o wieku opiera się na jednej próbie (brak niezależnej replikacji). |
| **Odtwarzalność i rzetelność** | średnia | Liczby z rejestru generowanego z plików, skrypty kontrolne, cytowania zweryfikowane w sieci. Słabo: dane wierszowe niedostępne (zgodnie z data statement); odtworzenie wymaga lokalnych cache poza gitem; 16 niewyjaśnionych rozbieżności (`DISCREPANCIES.md`); ujawnienie AI wymaga uzupełnienia o to, co faktycznie sprawdzili ludzie (`HUMAN_REVIEW.md`); logi audytów H1 eksportowane niepełnie. |
| **Jakość prezentacji** | średnia | Struktura czytelna, figury z podpisami ostrzegającymi. Słabo: 7 stron zamiast celu 6; figury zmniejszone (czytelność do sprawdzenia w PDF); gęsty tekst z wieloma liczbami; F5 duża i złożona; T3 drobnym drukiem; brak figury dla H1 (F7 nie istnieje), więc najmocniejszy wynik (H1) jest tylko w tekście i tabelach; brak odwołań do literatury poza pięcioma pozycjami (lista zamknięta). |

## Pięć miejsc najbardziej narażonych na zarzut w turnieju (do kartoteki obrony)

1. **Graf (a) i (b): wynik wstępny bez CI i P2, M1 jako baseline „struktury”, kalibracja p̂, wersja danych niezgodna** (D-06). Zarzut: główna teza (propensje) opiera się na wyniku bez niepewności i na pliku, którego haszu nie umiemy wskazać.
2. **H3a: wielkość efektu przy marginesie, kontrola aktywności i S2a.** OR ok. 1,13 z dolną granicą w marginesie, po kontroli aktywności w lme4 przedział obejmuje 1; brak identyfikacji w obrębie odbiorcy (M4 17 < 30). Zarzut: związek może być jakością lub aktywnością profilu.
3. **Estymator główny wybrany po wyniku (pooled vs GLMM) i wiele specyfikacji bez korekty.** Zarzut: stopnie swobody badacza; różne OR (1,13 vs 1,19, pooled vs GLMM w H2) bez przetestowanego wyjaśnienia.
4. **Instrument AI: jeden recenzent, nie w pełni ślepy; kategorie z decyzji recenzenta po zadaniu B poniżej reguły; specyfikacja zmieniana po wynikach.** Zarzut: wynik „styl życia vs zainteresowania” zależy od słownika (stosunek 3,05 → 1,41).
5. **Wiek: sufit 18–20, brak niezależnej replikacji, język „kara/niższa stawka” i mechanizm.** Zarzut: efekt może być artefaktem ekspozycji (feed) i składu próby, a „kierunek różnicy wieku” wynika z jednej populacji studenckiej.
