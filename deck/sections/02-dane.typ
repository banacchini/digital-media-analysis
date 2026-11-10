#import "../lib.typ": *

// Slajd 2: dane
#slide(
  n: 2,
  section: "Dane",
  title: [Mamy zachowanie młodej, studenckiej próby, nie decyzję o najmie],
  chips: chip-row(("d-swipes-all", "d-share-1820"), show-status: false),
  source: "docs/data-statement.md; rejestr: d-swipes-all, d-swipes-profile, d-share-1820",
)[
  #set text(size: 20pt)
  #grid(
    columns: (1fr, 1fr),
    gutter: 14pt,
    card("Źródło i skala", [
      Anonimizowany eksport z RentFriends, sześć tabel. W bazie #c("d-swipes-all") swipe'ów, z czego #c("d-swipes-profile") na profile.
      #v(4pt)
      #for t in ("users", "profile_history", "swipes", "matches", "chats", "listings") { pill(raw(t)) + h(4pt) }
    ]),
    card("Kto jest w danych", [
      Młoda, studencka, polska próba, samowybrana. #c("d-share-1820") swipe'ów trafia na profile 18–20.
    ]),
    card("Co w danych jest", bullets([profile i ich wersje], [swipe'y i matche], [metadane rozmów (bez treści)])),
    card("Czego nie ma", bullets([decyzji o najmie], [treści wiadomości], [zdjęć]), stroke: (left: 4pt + muted)),
  )
  #v(8pt)
  #block(width: 100%, fill: ink, radius: 6pt, inset: 12pt)[
    #set text(fill: bg)
    *Prywatność:* tylko wyniki zagregowane, komórki ≥ 5; zero `bio` i identyfikatorów użytkowników.
  ]
]

// Slajd 3: lejek i próby (T1)
#let t1row(lbl, a, b, v) = (lbl, a, b, v)
#slide(
  n: 3,
  section: "Dane",
  title: [Próby i wersje danych są jawne, wykluczenia ustalone z góry],
  chips: chip-row(("d-swipes-all", "d-pairs"), show-status: false),
  source: "paper/preprint/main.tex, T1; docs/data-contract-v1.md",
)[
  #set text(size: 20pt)
  #set par(leading: 0.45em)
  #table(
    columns: (1fr, auto, auto, auto),
    align: (left, right, right, left),
    stroke: (x: none, y: 0.6pt + base),
    inset: (x: 8pt, y: 5.5pt),
    fill: (_, y) => if y == 0 { track },
    table.header([*Krok / próba*], [*Swipe'y*], [*Nadawcy / odbiorcy*], [*Dane*]),
    [Wszystkie swipe'y w bazie], [#c("d-swipes-all")], [], [#ver("d-swipes-all")],
    [Swipe'y na profile], [#c("d-swipes-profile")], [], [#ver("d-swipes-profile")],
    [Bez Hyderabadu (#c("d-hyd-accounts") kont, #c("d-hyd-swipes") swipe'ów)], [#c("d-swipes-nohyd")], [], [#ver("d-swipes-nohyd")],
    [Znany wiek obu stron (H2, H3a)], [#c("d-swipes-age")], [#c("d-age-senders") / #c("d-age-receivers")], [#ver("d-swipes-age")],
    [Próba H1 (wspólnie znane pole stylu życia)], [#c("d-swipes-h1")], [#c("d-h1-senders") / #c("d-h1-receivers")], [#ver("d-swipes-h1")],
    [Macierz par płci F/M (H2)], [#c("d-sex-sample")], [], [#ver("d-sex-sample")],
    [Pary z decyzją obu stron (graf): pary / matche], [#c("d-pairs")], [#c("d-matches")], [#ver("d-pairs")],
  )
  #v(8pt)
  #grid(
    columns: (1fr, 1fr),
    gutter: 12pt,
    card("v0 i v1", [Różnią się tylko kolumnami pochodnymi od tagów. W próbie H1 zbiór zainteresowań zmienia się w #c("d-v1-interests-changed") swipe'ów.]),
    card("Granica", [Graf liczono na v0, którego pliku nie umiemy zweryfikować względem zapisanych sum kontrolnych.], stroke: (left: 4pt + muted)),
  )
]
