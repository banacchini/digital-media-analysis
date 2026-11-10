#import "../lib.typ": *

#modul-metoda(
  n: 7, modul: "Moduł 1 · skłonności węzłów (graf)",
  title: [Skłonności węzłów jako punkt odniesienia, protokół chroni przed wyciekiem],
  pytanie: [Ile niosą skłonności nadawców i odbiorców ponad cechy pary?],
  zmienne: [M0 cechy pary, M1 + skłonności, M2 + interakcja, M3 LightGCN; logLoss. M4 wycofany.],
  zabezp: [Kolumny wyciekowe poza cechami, foldy po parach, brak krawędzi testowych w treningu, baseline z permutacją.],
  status: [Wstępny: bez CI i P2; P1 zna skłonność nadawcy z jego innych swipe'ów.],
  poprawnie: [testy przecieku i baseline z permutacją.],
  dowod: [`tests/graph/test_graph.py`],
  slabosc: [brak CI i P2, skrócony trening, wersja danych v0 niezweryfikowana.],
  source: "tests/graph/; captions.md (F1); DISCREPANCIES.md D-06, D-10",
)

#modul-wynik(
  n: 8, modul: "Moduł 1 · skłonności węzłów (graf)",
  title: [Największy spadek błędu daje dodanie skłonności węzłów],
  steps: (
    (fig: "F1_s1", note: [Cechy pary (M0): logLoss z #c("g-naive") do #c("g-m0").]),
    (fig: "F1_s2", note: [Skłonności węzłów (M1): logLoss #c("g-m1"), krok #c("g-step-m0-m1").]),
    (fig: "F1_s3"),
  ),
  jak: [Protokół P1, logLoss. M2: #c("g-step-m1-m2"), M3: #c("g-step-m2-m3"), M3 względem M1: #c("g-step-m1-m3").],
  nie: [Nie struktura gustów: M1 przejmuje skłonności węzłów. Bez CI i P2.],
  chips: chip-row(("g-m1", "g-step-m0-m1"), status: "W"),
  source: "reports/graph/numbers.json; F1_s*.svg",
)

#slide(
  n: 9, section: "Moduł 2 · wzajemność (graf) · jak badamy i co wyszło",
  title: [Ponad skłonności zostaje nadwyżka matchów],
  chips: chip-row(("g-ratio", "g-obs-matches")),
  source: "reports/graph/numbers.json (results_b); GAPS.md #5; F6_s3.svg",
)[
  #set text(size: fs)
  #text(fill: muted)[Uniwersum: wszystkie pary z obustronną decyzją (#c("d-pairs")), bez selekcji po wyniku. Oczekiwane matche z M1 w cross-fittingu po parach; node bootstrap.]
  #chart("F6_s3", w: 74%)
  #card("Czego to nie znaczy", [Cztery nierozróżnione wyjaśnienia: gust, feed (G1), błędna kalibracja p̂, selekcja par. Kalibracji nie sprawdzono.], stroke: true)
]
