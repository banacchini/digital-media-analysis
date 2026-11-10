#import "../lib.typ": *

// Slajd 7: graf, jak badamy
#modul-metoda(
  n: 7,
  modul: "Moduł 1 · skłonności węzłów (graf)",
  title: [Skłonności węzłów to punkt odniesienia, a protokół chroni przed wyciekiem],
  pytanie: [Ile informacji o prawym swipe'u niosą skłonności nadawców i odbiorców ponad cechy pary?],
  zmienne: [Drabina: M0 cechy pary, M1 + skłonności węzłów, M2 + interakcja nadawca×odbiorca, M3 LightGCN. Miara: logLoss. M4 wycofany.],
  zabezp: [Kolumny wyciekowe poza cechami, foldy po parach, brak krawędzi testowych w grafie treningowym, baseline z permutacją.],
  status: [Wstępny: bez CI i bez P2 dla drabiny; kryterium z prerejestracji (CI bez zera) niezweryfikowane. P1: skłonność nadawcy znana z jego innych swipe'ów.],
  poprawnie: [Testy przecieku i baseline z permutacją.],
  dowod: [`tests/graph/test_graph.py`],
  slabosc: [Brak CI i P2, skrócony trening, wersja danych v0 niezweryfikowana.],
  source: "tests/graph/; reports/figures/captions.md (F1); docs/preprint/DISCREPANCIES.md D-06, D-10",
)

// Slajd 8: graf, co wyszło (F1, trzy kroki)
#modul-wynik(
  n: 8,
  modul: "Moduł 1 · skłonności węzłów (graf)",
  title: [Największy spadek błędu daje dodanie skłonności węzłów],
  steps: (
    (fig: "F1_s1", note: [Cechy pary (M0) niewiele poprawiają względem zgadywania: logLoss z #c("g-naive") do #c("g-m0").]),
    (fig: "F1_s2", note: [Dodanie skłonności węzłów (M1) obniża logLoss do #c("g-m1"), krok #c("g-step-m0-m1").]),
    (fig: "F1_s3"),
  ),
  jak: [Protokół P1, logLoss. M2: #c("g-step-m1-m2"), M3: #c("g-step-m2-m3"), M3 względem M1: #c("g-step-m1-m3").],
  nie: [Nie struktura gustów: M1 przejmuje skłonności węzłów. Bez CI i P2; AUC z P1 nie dotyczy nowego użytkownika.],
  chips: chip-row(("g-m1", "g-step-m0-m1"), status: "W"),
  source: "reports/graph/numbers.json; reports/figures/typst/chart/F1_s*.svg",
)

// Slajd 9: wzajemność (metoda i wynik na jednym slajdzie)
#slide(
  n: 9,
  section: "Moduł 2 · wzajemność (graf) · jak badamy i co wyszło",
  title: [Ponad skłonności zostaje nadwyżka matchów],
  chips: chip-row(("g-ratio", "g-obs-matches")),
  source: "reports/graph/numbers.json (results_b); reports/figures/GAPS.md #5; F6_s3.svg",
)[
  #set text(size: 20pt)
  #set par(leading: 0.5em)
  #block(width: 100%, fill: track, radius: 6pt, inset: (x: 11pt, y: 7pt))[
    *Uniwersum:* wszystkie pary z obustronną decyzją (#c("d-pairs")), bez selekcji po wyniku. \
    *Oczekiwane matche:* z M1 w cross-fittingu po parach. *Przedział:* node bootstrap.
  ]
  #chart("F6_s3", w: 75%)
  #block(width: 100%, fill: track, radius: 6pt, inset: (x: 11pt, y: 7pt), stroke: (left: 4pt + muted))[
    #label("Czego to nie znaczy") \
    Cztery nierozróżnione wyjaśnienia: wspólny gust, feed (G1), błędna kalibracja p̂, selekcja par. Kalibracji nie sprawdzono.
  ]
]
