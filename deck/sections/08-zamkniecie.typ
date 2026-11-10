#import "../lib.typ": *

// Slajd 17: tabela pięciu modułów i powrót do tezy
#slide(
  n: 17,
  section: "Zamknięcie",
  title: [Wyniki układają się w jedną tezę: skłonności, potem demografia, potem dopasowanie],
  source: "paper/preprint/main.tex (T3); rejestr twierdzeń (statusy i wersje danych z claims.json)",
)[
  #set text(size: 20pt)
  #set par(leading: 0.45em)
  #table(
    columns: (auto, 1fr, auto, auto),
    align: (left, left, left, left),
    stroke: (x: none, y: 0.6pt + base),
    inset: (x: 8pt, y: 6pt),
    fill: (_, y) => if y == 0 { track },
    table.header([*Moduł*], [*Wynik jednym zdaniem*], [*Status*], [*Dane*]),
    [1 Skłonności węzłów (graf)], [M1 obniża logLoss z #c("g-m0") do #c("g-m1")], [#status-chip("W", words: false)], [#ver("g-m1")],
    [2 Wzajemność (graf)], [obserwowane do oczekiwanych matchy: #c("g-ratio")], [#chips-of(("g-ratio",))], [#ver("g-ratio")],
    [3 Płeć i wiek (H2)], [profile F wyższa stawka; starszy odbiorca: OR #c("h2-or-older-by-1")], [#chips-of(("h2-gap-F", "h2-or-older-by-1"))], [#ver("h2-gap-F")],
    [4 Styl życia (H1)], [niepotwierdzona: różnica przyrostów #c("h1-crit-diff")], [#chips-of(("h1-crit-diff", "h1-share-age"))], [#ver("h1-crit-diff")],
    [5 Staranność bio (H3a)], [OR #c("h3a-m2"), po kontroli aktywności #c("h3a-activity-m2")], [#chips-of(("h3a-m2", "h3a-activity-m2"))], [#ver("h3a-m2")],
  )
  #v(8pt)
  #block(width: 100%, fill: ink, radius: 6pt, inset: 12pt)[
    #set text(fill: bg)
    *Powrót do tezy.* Skłonności węzłów, potem demografia pary, potem deklarowane dopasowanie; wszystko warunkowo na ekspozycji (G1), nie przyczyna i nie decyzja o najmie.
  ]
]

// Slajd 18: gdzie jesteśmy słabi i co poprawiliśmy
#let item(t, d) = (text(size: 20pt)[#t #text(size: 14pt, fill: muted)[#d]],)
#slide(
  n: 18,
  section: "Zamknięcie",
  title: [Znamy swoje słabe punkty i wiemy, co poprawiliśmy],
  source: "docs/preprint/RUBRIC_CHECK.md; DISCREPANCIES.md; reports/figures/GAPS.md; docs/{h1,h2,h3a}/audit-fixes-*.md",
)[
  #set par(leading: 0.45em)
  #grid(
    columns: (1fr, 1fr),
    gutter: 12pt,
    card("Gdzie jesteśmy słabi", [
      #set text(size: 20pt)
      #list(
        marker: text(fill: accent)[•],
        spacing: 0.5em,
        [Graf: wstępny, bez CI i P2, wersja danych v0 niezweryfikowana. #text(size: 14pt, fill: muted)[DISCREPANCIES D-06]],
        [H3a: wielkość niepewna, po kontroli aktywności maleje. #text(size: 14pt, fill: muted)[audit-fixes H3a, Z5]],
        [Estymator główny wybrany po wyniku, wiele specyfikacji bez korekty. #text(size: 14pt, fill: muted)[HUMAN_REVIEW \#1]],
        [Instrument AI: jeden recenzent, słownik tagów po wynikach. #text(size: 14pt, fill: muted)[tag-validation/decisions.md]],
        [Wiek: sufit 18–20, brak niezależnej replikacji. #text(size: 14pt, fill: muted)[RUBRIC_CHECK \#5]],
      )
    ]),
    card("Co wycofaliśmy lub poprawiliśmy", [
      #set text(size: 20pt)
      #list(
        marker: text(fill: accent)[•],
        spacing: 0.5em,
        [M4 wycofany: zgodny z M1 do czwartego miejsca po przecinku. #text(size: 14pt, fill: muted)[DISCREPANCIES D-10]],
        [Estymator SE w H2 zmieniony po zobaczeniu wyniku (lme4 zamiast GPBoost), opisany jawnie. #text(size: 14pt, fill: muted)[audit-fixes H2, incydent 3]],
        [Rozbieżności danych zapisane, nie rozstrzygnięte po cichu. #text(size: 14pt, fill: muted)[DISCREPANCIES]],
        [Wiek w H1 czytany wcześniej jako podobieństwo, teraz jako kierunek. #text(size: 14pt, fill: muted)[audit-fixes H1, Z3]],
        [Błąd własnego kodu (model zerowy w CV) naprawiony przed wynikami. #text(size: 14pt, fill: muted)[audit-fixes H2, Z4d]],
      )
    ]),
  )
]
