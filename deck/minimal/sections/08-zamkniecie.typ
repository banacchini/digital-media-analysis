#import "../lib.typ": *

#slide(
  n: 17, section: "Zamknięcie", title: [Jedna teza: skłonności, potem demografia, potem dopasowanie],
  source: "paper/preprint/main.tex (T3); rejestr twierdzeń",
)[
  #set text(size: 16pt)
  #table(
    columns: (auto, 1fr, auto, auto),
    align: left,
    stroke: (x: none, y: 0.5pt + base),
    inset: (x: 8pt, y: 8pt),
    table.header(..([Moduł], [Wynik], [Status], [Dane]).map(t => text(fill: muted)[#t])),
    [1 Skłonności węzłów], [M1 obniża logLoss z #c("g-m0") do #c("g-m1")], [#status-chip("W", words: false)], [#ver("g-m1")],
    [2 Wzajemność], [obserwowane do oczekiwanych matchy: #c("g-ratio")], [#chips-of(("g-ratio",))], [#ver("g-ratio")],
    [3 Płeć i wiek], [profile F wyższa stawka; starszy odbiorca: OR #c("h2-or-older-by-1")], [#chips-of(("h2-gap-F", "h2-or-older-by-1"))], [#ver("h2-gap-F")],
    [4 Styl życia], [niepotwierdzona: różnica przyrostów #c("h1-crit-diff")], [#chips-of(("h1-crit-diff", "h1-share-age"))], [#ver("h1-crit-diff")],
    [5 Staranność bio], [OR #c("h3a-m2"), po kontroli aktywności #c("h3a-activity-m2")], [#chips-of(("h3a-m2", "h3a-activity-m2"))], [#ver("h3a-m2")],
  )
  #v(1fr)
  #block(width: 100%, inset: (left: 14pt, y: 3pt), stroke: (left: 3pt + accent))[
    #set text(size: 18pt)
    Wszystko warunkowo na ekspozycji (G1): nie przyczyna i nie decyzja o najmie.
  ]
]

#slide(
  n: 18, section: "Zamknięcie", title: [Znamy swoje słabe punkty i wiemy, co poprawiliśmy],
  source: "RUBRIC_CHECK.md; DISCREPANCIES.md; docs/{h1,h2,h3a}/audit-fixes-*.md",
)[
  #set text(size: 16pt)
  #set par(leading: 0.5em)
  #let it(t, d) = [#t #text(size: 12pt, fill: muted)[#d]]
  #grid(
    columns: (1fr, 1fr),
    gutter: 36pt,
    card("Gdzie jesteśmy słabi", list(
      marker: text(fill: accent)[•], spacing: 0.7em,
      it([Graf wstępny, bez CI i P2, wersja v0 niezweryfikowana.], [D-06]),
      it([H3a: wielkość niepewna, po kontroli aktywności maleje.], [audit-fixes H3a, Z5]),
      it([Estymator główny wybrany po wyniku, bez korekty wielokrotności.], [HUMAN_REVIEW \#1]),
      it([Instrument AI: jeden recenzent, słownik tagów po wynikach.], [decisions.md]),
      it([Wiek: sufit 18–20, brak niezależnej replikacji.], [RUBRIC_CHECK \#5]),
    )),
    card("Co wycofaliśmy lub poprawiliśmy", list(
      marker: text(fill: accent)[•], spacing: 0.7em,
      it([M4 wycofany.], [DISCREPANCIES D-10]),
      it([Zmiana estymatora SE w H2 po wyniku, opisana jawnie.], [audit-fixes H2, incydent 3]),
      it([Rozbieżności danych zapisane, nie rozstrzygnięte po cichu.], [DISCREPANCIES]),
      it([Wiek w H1: wcześniej podobieństwo, teraz kierunek.], [audit-fixes H1, Z3]),
      it([Błąd modelu zerowego w CV naprawiony przed wynikami.], [audit-fixes H2, Z4d]),
    )),
  )
]
