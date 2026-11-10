#import "../lib.typ": *

// Slajd 10: H2 jak badamy
#modul-metoda(
  n: 10,
  modul: "Moduł 3 · płeć i wiek (H2)",
  title: [Płeć i wiek liczymy na stawkach i modelu z kontrolami, z klastrami po obu stronach],
  pytanie: [Czy stawka prawych swipe'ów zależy od pary płci i od kierunku różnicy wieku?],
  zmienne: [Macierz stawek (bootstrap po nadawcach); pooled z kontrolami; GLMM jako druga skala.],
  zabezp: [Kierunek różnicy wieku, nie "podobieństwo"; walidacja po nadawcach i po odbiorcach.],
  status: [Płeć: eksploracyjne. Wiek: post hoc, nie replikacja H1 (te same dane).],
  poprawnie: [Błąd własnego kodu (model zerowy w CV) naprawiony przed wynikami.],
  dowod: [`docs/h2/audit-fixes-2026-11-10.md`, Z4d],
  slabosc: [Rozbicie płci wymaga nietestowalnego założenia symetrii.],
  source: "docs/h2/audit-fixes-2026-11-10.md; docs/preprint/HUMAN_REVIEW.md #6, #7",
)

// Slajd 11: H2 płeć
#modul-wynik(
  n: 11,
  modul: "Moduł 3 · płeć i wiek (H2)",
  title: [Profile kobiet mają wyższą stawkę prawych swipe'ów u obu grup nadawców],
  steps: ((fig: "F2_s3"),),
  jak: [Stawki surowe, bootstrap po nadawcach. Luki: #c("h2-gap-F") u nadawców F, #c("h2-gap-M") u M, bez przedziału.],
  nie: [Nie wskazuje, czyje profile są chciane: to zachowanie wśród profili pokazanych przez feed (G1).],
  chips: chip-row(("h2-rate-FF", "h2-gap-F")),
  source: "reports/figures/captions.md (F2); F2_s3.svg",
)

// Slajd 12: H2 wiek
#modul-wynik(
  n: 12,
  modul: "Moduł 3 · płeć i wiek (H2)",
  title: [Stawka maleje dla starszych odbiorców: to kierunek różnicy, nie podobieństwo wieku],
  steps: ((fig: "F3_s3"),),
  jak: [OR z kontrolami (pooled): starszy o jedno pasmo #c("h2-or-older-by-1"), o dwa i więcej #c("h2-or-older-by-2plus").],
  nie: [Nie replikacja H1 i nie preferencja rówieśników: młodszych odbiorców brak (sufit pasma 18–20).],
  chips: chip-row(("h2-or-older-by-1", "h2-age-rate-0")),
  source: "reports/figures/captions.md (F3); F3_s3.svg",
)
