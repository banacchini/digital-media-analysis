#import "../lib.typ": *

#let step(name, desc) = box(width: 100%)[
  #text(size: 15pt, weight: "bold")[#name] \
  #text(size: fsm, fill: muted)[#desc]
]
#slide(
  n: 4, section: "Metodologia ogólna", title: [Swipe A→B, cechy z dnia swipe'a, jawne granice],
  source: "docs/codebook.md; rejestr: d-asof-first-sender",
)[
  #set text(size: fs)
  #grid(
    columns: (1fr,) * 7,
    column-gutter: 8pt,
    step("Dane", [eksport, 6 tabel]), step("Wykluczenia", [Hyderabad]), step("As-of", [cechy z dnia swipe'a]),
    step("Próby", [wiek, H1, płeć, graf]), step("Modele", [pooled, GLMM, graf]), step("Odporność", [klastry, foldy]),
    step("Rejestr", [każda liczba ma id]),
  )
  #v(1fr)
  #rule()
  #v(14pt)
  #grid(
    columns: (1fr, 1fr, 1fr),
    gutter: 28pt,
    card("Operacjonalizacja", [Swipe A→B na profil; wynik to prawy swipe.]),
    card("As-of i jego granica", [Cechy z wersji profilu z dnia swipe'a. Czas znamy do dnia; dla #c("d-asof-first-sender") swipe'ów to pierwsza wersja profilu nadawcy.]),
    card("Granice interpretacji", [Ekspozycję wyznacza feed (G1). Prawy swipe nie jest decyzją o najmie.], stroke: true),
  )
  #v(2fr)
]

#let legend(l, t) = (status-chip(l, words: false), text(size: 15pt)[#t])
#slide(
  n: 5, section: "Metodologia ogólna", title: [Ten sam użytkownik w wielu parach: niepewność po klastrach],
  source: "paper/preprint/main.tex, §3; HUMAN_REVIEW.md #1, #8; rejestr: h2-var-sender",
)[
  #set text(size: fs)
  #v(0.5fr)
  #grid(
    columns: (1fr, 1fr, 1fr),
    gutter: 28pt,
    card("Niezależność", [Błędy klastrowane po nadawcy i odbiorcy, bootstrap po obu stronach. Wariancja efektu nadawcy w GLMM: #c("h2-var-sender").]),
    card("Estymatory", [Główny: pooled. Druga skala: GLMM (inne OR, nie replikacja). *Pooled wybraliśmy po obejrzeniu wyników.*]),
    card("Statusy", grid(
      columns: (auto, 1fr), row-gutter: 5pt, column-gutter: 8pt, align: horizon,
      ..legend("K", [kryterium przed wynikami]), ..legend("PR", [reguła przed wynikami]),
      ..legend("PH", [po obejrzeniu wyników]), ..legend("E", [wyniki przed hipotezą]),
    )),
  )
  #v(1.5fr)
  #text(size: 14pt, fill: muted)[Wnioski warunkowe na ekspozycji; status dotyczy specyfikacji, nie danych. Bez korekty wielokrotności.]
]

#slide(
  n: 6, section: "Metodologia ogólna", title: [Instrument AI sprawdzony względem człowieka; zadanie B nie przeszło],
  source: "paper/preprint/main.tex, T2; docs/tag-validation/decisions.md; docs/ai-disclosure.md",
)[
  #set text(size: 16pt)
  #v(0.4fr)
  #table(
    columns: (1fr, auto, auto, auto, auto, auto),
    align: (left, right, right, right, right, left),
    stroke: (x: none, y: 0.5pt + base),
    inset: (x: 8pt, y: 6pt),
    table.header(..([Zadanie], [n], [Zgodność], [κ (90% CI)], [Zg. ważona], [Reguła]).map(t => text(fill: muted)[#t])),
    [A: mapowanie tagów], [#c("t2-a-n")], [#c("t2-a-agree")], [#c("t2-a-kappa") (#cci("t2-a-kappa"))], [#c("t2-a-weighted")], [spełniona],
    [B: kategoryzacja], [#c("t2-b-n")], [#c("t2-b-agree")], [#c("t2-b-kappa") (#cci("t2-b-kappa"))], [#c("t2-b-weighted")], [*niespełniona*],
  )
  #v(14pt)
  #set text(size: fs)
  #grid(
    columns: (1fr, 1fr, 1fr),
    gutter: 28pt,
    card("Walidacja", [Próg zgodności ważonej: #c("t2-threshold"). B go nie spełnia, więc kategorie to decyzje recenzenta.]),
    card("Słabość", [Jeden recenzent, nie w pełni ślepy; κ to zgodność z codebookiem, nie poprawność.], stroke: true),
    card("Ujawnienie AI", [`docs/ai-disclosure.md`, `logs/ai/`. Incydent: `uv run --active`. Sumy kontrolne, cache, rejestr liczb.]),
  )
]
