#import "../lib.typ": *

// Slajd 4: jak mierzymy
#let step(name, desc) = (
  box(width: 100%, fill: track, radius: 5pt, inset: (x: 9pt, y: 5pt), text(size: 18pt, weight: "bold")[#name]),
  text(size: 18pt)[#desc],
)
#slide(
  n: 4,
  section: "Metodologia ogólna",
  title: [Mierzymy swipe A→B z cechami z dnia swipe'a i znamy granice tej miary],
  source: "docs/codebook.md; docs/data-statement.md; rejestr: d-asof-first-sender",
)[
  #set text(size: 18pt)
  #grid(
    columns: (0.46fr, 0.54fr),
    gutter: 18pt,
    [
      #label("Droga od danych do wniosku")
      #v(3pt)
      #grid(
        columns: (5.2cm, 1fr),
        row-gutter: 5pt,
        column-gutter: 10pt,
        align: horizon,
        ..step("Dane", [eksport, sześć tabel]),
        ..step("Wykluczenia", [Hyderabad, z góry]),
        ..step("As-of", [cechy z dnia swipe'a]),
        ..step("Próby", [wiek, H1, płeć, graf]),
        ..step("Modele", [pooled, GLMM, graf]),
        ..step("Odporność", [klastry, foldy, scenariusze]),
        ..step("Rejestr", [każda liczba ma id]),
      )
    ],
    [
      #card("Operacjonalizacja", [Swipe A→B na profil; wynik to prawy swipe.])
      #v(6pt)
      #card("Reguła as-of i jej granica", [Cechy z wersji profilu z dnia swipe'a, bez informacji z przyszłości. Czas znamy do dnia; dla #c("d-asof-first-sender") swipe'ów to pierwsza wersja profilu nadawcy.])
      #v(6pt)
      #card("Granice interpretacji", [Ekspozycję wyznacza feed (G1). Prawy swipe nie jest decyzją o najmie.], stroke: (left: 4pt + muted))
    ],
  )
]

// Slajd 5: jak chronimy się przed błędami
#let legend(l, t) = (status-chip(l, words: false), text(size: 18pt)[#t])
#slide(
  n: 5,
  section: "Metodologia ogólna",
  title: [Ten sam użytkownik jest w wielu parach, więc niepewność liczymy po klastrach],
  source: "paper/preprint/main.tex, §3; docs/preprint/HUMAN_REVIEW.md #1, #8; rejestr: h2-var-sender",
)[
  #set text(size: 18pt)
  #grid(
    columns: (1fr, 1fr, 1.25fr),
    gutter: 10pt,
    card("Niezależność obserwacji", [
      Błędy klastrowane po nadawcy i odbiorcy, bootstrap po obu stronach, walidacja po nadawcach. Wariancja efektu nadawcy w GLMM: #c("h2-var-sender").
    ]),
    card("Estymatory", [
      Główny: pooled. Druga skala: GLMM (OR warunkowe, nie replikacja). *Pooled wybraliśmy po obejrzeniu wyników.*
    ]),
    card("Statusy analiz", grid(
      columns: (auto, 1fr),
      row-gutter: 6pt,
      column-gutter: 8pt,
      align: horizon,
      ..legend("K", [kryterium przed wynikami]),
      ..legend("PR", [reguła przed wynikami]),
      ..legend("PH", [po obejrzeniu wyników]),
      ..legend("E", [wyniki widziane przed hipotezą]),
    )),
  )
  #v(8pt)
  #card("Język i granice", [Wnioski są warunkowe na ekspozycji, a status dotyczy specyfikacji, nie danych. Nie korygujemy wielokrotności, a liczba specyfikacji jest duża.], stroke: (left: 4pt + muted))
]

// Slajd 6: instrument AI i uczciwość procesu (T2)
#slide(
  n: 6,
  section: "Metodologia ogólna",
  title: [Instrument AI zwalidowaliśmy względem człowieka; zadanie B nie przeszło, więc zdecydował człowiek],
  source: "paper/preprint/main.tex, T2; docs/tag-validation/decisions.md; docs/ai-disclosure.md; docs/h1/audit-fixes-2026-11-08.md",
)[
  #set text(size: 18pt)
  #set par(leading: 0.45em)
  #table(
    columns: (1fr, auto, auto, auto, auto, auto),
    align: (left, right, right, right, right, left),
    stroke: (x: none, y: 0.6pt + base),
    inset: (x: 7pt, y: 3.5pt),
    fill: (_, y) => if y == 0 { track },
    table.header([*Zadanie*], [*n*], [*Zgodność*], [*κ (90% CI)*], [*Zg. ważona*], [*Reguła*]),
    [A: mapowanie tagów], [#c("t2-a-n")], [#c("t2-a-agree")], [#c("t2-a-kappa") (#cci("t2-a-kappa"))], [#c("t2-a-weighted")], [spełniona],
    [B: kategoryzacja], [#c("t2-b-n")], [#c("t2-b-agree")], [#c("t2-b-kappa") (#cci("t2-b-kappa"))], [#c("t2-b-weighted")], [*niespełniona*],
  )
  #v(7pt)
  #grid(
    columns: (1fr, 1fr, 1fr),
    gutter: 10pt,
    card("Walidacja", [Reguła: zgodność ważona swipe'ami co najmniej #c("t2-threshold"). B jej nie spełnia, więc kategorie pochodzą z decyzji recenzenta.]),
    card("Jawna słabość", [Jeden recenzent, nie w pełni ślepy względem propozycji agenta. κ mierzy zgodność z codebookiem, nie poprawność kategorii.], stroke: (left: 4pt + muted)),
    card("Ujawnienie i odtwarzalność", [
      Kto i do czego: `docs/ai-disclosure.md`, logi w `logs/ai/`. Incydent: `uv run --active` odtworzył środowisko wirtualne. Sumy kontrolne v0 i v1, cache, rejestr z lintem liczb.
    ]),
  )
]
