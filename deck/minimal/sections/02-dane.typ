#import "../lib.typ": *

#slide(
  n: 2, section: "Dane", title: [Młoda, studencka próba; nie ma decyzji o najmie],
  chips: chip-row(("d-swipes-all", "d-share-1820"), show-status: false),
  source: "docs/data-statement.md; rejestr: d-swipes-all, d-swipes-profile, d-share-1820",
)[
  #set text(size: fs)
  #v(0.6fr)
  #grid(
    columns: (1fr, 1fr, 1fr),
    gutter: 28pt,
    card("Źródło i skala", [Anonimizowany eksport RentFriends, sześć tabel. #c("d-swipes-all") swipe'ów, #c("d-swipes-profile") na profile. #c("d-share-1820") trafia na profile 18–20.]),
    card("Jest", [profile i ich wersje, swipe'y, matche, metadane rozmów]),
    card("Nie ma", [decyzji o najmie, treści wiadomości, zdjęć], stroke: true),
  )
  #v(1fr)
  #rule()
  #text(size: 14pt, fill: muted)[Prywatność: tylko wyniki zagregowane, komórki ≥ 5; zero `bio` i identyfikatorów.]
]

#slide(
  n: 3, section: "Dane", title: [Próby i wersje danych są jawne],
  chips: chip-row(("d-swipes-all", "d-pairs"), show-status: false),
  source: "paper/preprint/main.tex, T1; docs/data-contract-v1.md",
)[
  #set text(size: 16pt)
  #table(
    columns: (1fr, auto, auto, auto),
    align: (left, right, right, left),
    stroke: (x: none, y: 0.5pt + base),
    inset: (x: 8pt, y: 5pt),
    table.header(text(fill: muted)[Krok / próba], text(fill: muted)[Swipe'y], text(fill: muted)[Nadawcy / odbiorcy], text(fill: muted)[Dane]),
    [Wszystkie swipe'y], [#c("d-swipes-all")], [], [#ver("d-swipes-all")],
    [Na profile], [#c("d-swipes-profile")], [], [#ver("d-swipes-profile")],
    [Bez Hyderabadu (#c("d-hyd-accounts") kont)], [#c("d-swipes-nohyd")], [], [#ver("d-swipes-nohyd")],
    [Znany wiek (H2, H3a)], [#c("d-swipes-age")], [#c("d-age-senders") / #c("d-age-receivers")], [#ver("d-swipes-age")],
    [Próba H1], [#c("d-swipes-h1")], [#c("d-h1-senders") / #c("d-h1-receivers")], [#ver("d-swipes-h1")],
    [Macierz par płci F/M (H2)], [#c("d-sex-sample")], [], [#ver("d-sex-sample")],
    [Pary z decyzją obu stron (graf): pary / matche], [#c("d-pairs")], [#c("d-matches")], [#ver("d-pairs")],
  )
  #v(1fr)
  #text(size: 14pt, fill: muted)[v0 i v1 różnią się tylko kolumnami pochodnymi od tagów. Graf liczono na v0, niezweryfikowanej względem sum kontrolnych.]
]
