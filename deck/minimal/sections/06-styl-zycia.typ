#import "../lib.typ": *

#modul-metoda(
  n: 13, modul: "Moduł 4 · styl życia i zainteresowania (H1)",
  title: [Kryterium H1 zapisane przed wynikami, wynik w kierunku przeciwnym],
  pytanie: [Czy zgodność stylu życia wiąże się z prawym swipe'em silniej niż wiek i zainteresowania?],
  zmienne: [Bloki: wiek, styl życia, zainteresowania. Przyrost ΔLL, bootstrap klastrowy.],
  zabezp: [Tasowanie odbiorców; walidacja po nadawcach; 12 scenariuszy, w tym słownik tagów.],
  status: [Kryterium z karty M1 sprzed wyników (konfirmacyjne); reszta post hoc.],
  poprawnie: [identyczne kontrole we wszystkich blokach.],
  dowod: [`docs/h1/audit-fixes-2026-11-08.md`, Z1],
  slabosc: [ΔLL zawyża dowód; słownik tagów zmieniony po wynikach.],
  source: "docs/h1/audit-fixes-2026-11-08.md; HUMAN_REVIEW.md #9, #10",
)

#modul-wynik(
  n: 14, modul: "Moduł 4 · styl życia i zainteresowania (H1)",
  title: [H1 niepotwierdzona: po wieku styl życia dodaje niewiele],
  steps: ((fig: "F7_s2"),),
  jak: [Różnica przyrostów #cv("h1-crit-diff"): kierunek przeciwny. Wiek to #c("h1-share-age") sumy przyrostów.],
  nie: [Nie wynika, że styl życia jest bez znaczenia: duże braki w polach. Stosunek do zainteresowań nierozstrzygnięty.],
  chips: chip-row(("h1-crit-diff", "h1-share-age")),
  source: "captions.md (F7); F7_s2.svg",
)
