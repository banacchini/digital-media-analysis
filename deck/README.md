# Prezentacja M2 (Typst)

Slajdy na turniej red teamingu: 18 slajdów głównych (20 stron PDF, bo F1 ma trzy kroki), potem zapas (Z1 do Z8). Zarys: `OUTLINE.md`, notatki prelegenta: `NOTES.md`.

## Jak zbudować

```bash
scripts/refresh_deck.sh        # claims.json -> 3 kontrole -> deck/main.pdf
```

Wymaga: `typst` (0.15), fontów Lato i C059, `uv` (`uv run --frozen`). Kompilacja ręczna: `typst compile --root . deck/main.typ deck/main.pdf` (z katalogu repozytorium; `--root .` jest potrzebny, bo wykresy leżą w `reports/figures/typst/chart/`).

## Pliki

| Plik | Rola |
|---|---|
| `main.typ` | składa sekcje, ustawia stronę 16:9 (jak `reports/figures/typst/_test.typ`) |
| `lib.typ` | szablon: kolory, `slide`, `modul-metoda`, `modul-wynik`, `chip-row`, helpery liczb |
| `sections/NN-*.typ` | po jednej sekcji (do edycji osobno) |
| `claims.json` | **generowany** z `docs/preprint/claims.yaml` (`scripts/build_claims_json.py`); nie edytować |
| `OUTLINE.md`, `NOTES.md` | zarys i notatki prelegenta (ręczne) |

Helpery liczb: `#c("id")` wartość, `#cci("id")` przedział, `#cv("id")` wartość z przedziałem, `#ver("id")` wersja danych, `#chip-row(("id", ...))` chipy statusu i wersji z rejestru.

## Kontrole (`scripts/refresh_deck.sh` uruchamia wszystkie)

- `check_deck_numbers.py`: w `.typ` brak liczb dziesiętnych z przecinkiem i liczb ≥ 100 poza helperami.
- `check_deck_phrases.py`: zakazane sformułowania (lista z `scripts/lint_preprint_phrases.py`), także w `NOTES.md`.
- `check_deck_drift.py`: id użyte w decku, których nie ma w `claims.yaml` (błąd) lub w `main.tex` (ostrzeżenie).

## Co odświeża się automatycznie, a co nie

**Automatycznie** (po zmianie rejestru lub `main.tex` i `scripts/refresh_deck.sh`): liczby w tekście slajdów i tabelach T1, T2, T3 oraz tabeli pięciu modułów, statusy i wersje danych na chipach, ostrzeżenia o id, których nie ma już w preprincie.

**Ręcznie:**

- tekst slajdów (komunikaty, punkty, pola „Jak badamy", „Czego to nie znaczy") i `NOTES.md`; kontrola fraz łapie tylko zakazane słowa, nie zgodność sensu z preprintem;
- wykresy: to pliki SVG z `reports/figures/typst/chart/` (liczby są w nich wpisane przy generowaniu; po zmianie danych trzeba je przebudować osobno, a deck ich nie sprawdza);
- chip „wstępne" (W) przy grafie: w rejestrze te wpisy mają status „eksploracyjne", a „wstępne" pochodzi z T3 preprintu (`main.tex`); wpisane ręcznie w `04-graf.typ`, `08-zamkniecie.typ`, `09-bonus-zapas.typ`;
- kolumna „Reguła" w T2 (spełniona/niespełniona) i podział wierszy T3 (wycofane): ręcznie;
- czasy i liczba slajdów w `OUTLINE.md` i `NOTES.md`;
- odesłania do plików i numerów (`HUMAN_REVIEW #…`, `GAPS #…`): ręcznie.

Pozycje `tylko-notatka` i „[własne]" z rejestru nie trafiają do `claims.json`, więc użycie ich id w decku zatrzyma kontrolę driftu.

## Wariant minimalny (`deck/minimal/`)

Wersja pełna: treść 18 pt, drobny druk 12 pt, tytuły 30 pt, wykresy w 82% szerokości obszaru treści (S1–S7 na slajdzie 16 przy wykresie 70%). Informacja o wersji danych grafu (v0) została z obu wariantów usunięta ze slajdów (zostaje w `DISCREPANCIES.md` D-06 i w odpowiedziach „Jeśli zapytają" w `NOTES.md`).

Wariant minimalny: kopia z mniejszą ilością tekstu i bez wypełnionych kart: treść 17 pt, drobny druk 12 pt, tytuły 28 pt (w wersji pełnej: 20 / 14 / 34 pt), więcej wolnej przestrzeni. Ta sama struktura (18 slajdów, 20 stron głównych + 8 zapasu = 28 stron) i te same liczby (`../claims.json`), własny `lib.typ` i `sections/`. Wersja pełna jest bez zmian.

- Budowa: `scripts/refresh_deck.sh` kompiluje oba warianty; ręcznie `typst compile --root . deck/minimal/main.typ deck/minimal/main.pdf`.
- Trzy kontrole obejmują oba warianty.
- Teksty slajdów są utrzymywane osobno w obu wariantach: zmiana w `deck/sections/` nie przenosi się do `deck/minimal/sections/`. Notatki prelegenta (`NOTES.md`) dotyczą obu.
- Fonty poniżej 20 pt łamią regułę czytelności z promptu (treść ≥ 20 pt, drobny druk ≥ 14 pt); to świadomy wybór tego wariantu.
