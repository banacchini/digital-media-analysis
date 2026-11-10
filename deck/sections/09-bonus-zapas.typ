#import "../lib.typ": *

// Bonus: ciekawostka z toru badań (poza czasem, poza preprintem)
#page(
  header: grid(
    columns: (1fr, auto),
    align: (left + horizon, right + horizon),
    text(size: 14pt, fill: muted, tracking: 0.5pt)[BONUS · POZA CZASEM],
    box(stroke: 1.2pt + ink, radius: 4pt, inset: (x: 8pt, y: 3pt), text(size: 14pt)[nieobjęte preprintem]),
  ),
  footer: grid(
    columns: (1fr, auto),
    align: (left + bottom, right + bottom),
    src[Źródło: reports/figures/GAPS.md \#2, \#3; docs/preprint/DISCREPANCIES.md D-13; F4_poc.svg],
    text(size: 14pt, fill: muted)[B],
  ),
)[
  #block(text(font: head-font, size: 34pt, weight: "bold")[#par(leading: 0.38em)[Ciekawostka z toru badań: ligi pożądania]])
  #v(4pt)
  #grid(
    columns: (0.5fr, 0.5fr),
    gutter: 16pt,
    [
      #block(width: 100%, fill: warn, stroke: 3pt + ink, radius: 6pt, inset: 10pt)[
        #text(fill: white, weight: "bold", size: 20pt)[ROBOCZE: znany błąd mapowania indeksów, nie interpretujemy kształtu krzywej]
      ]
      #v(4pt)
      #align(center, image("/reports/figures/typst/chart/F4_poc.svg", width: 88%))
    ],
    [
      #card("Pomysł", [Czy szansa, że odbiorca B odwzajemni prawy swipe nadawcy A, maleje wraz z różnicą pożądania między nimi (pożądanie z efektu odbiorcy w M1)?])
      #v(6pt)
      #card("Status", [Analiza wycofana, poza preprintem. Bez wniosków i bez liczb z krzywej.], stroke: (left: 4pt + warn))
    ],
  )
]

// Zapas Z1: T3 (rejestr statusów analiz)
#let st(ids) = chips-of(ids)
#slide(
  n: "Z1",
  section: "Zapas · rejestr statusów analiz (T3)",
  title: [Rejestr statusów analiz],
  source: "paper/preprint/main.tex, T3; rejestr twierdzeń",
)[
  #set text(size: 20pt)
  #set par(leading: 0.4em)
  #table(
    columns: (1.15fr, auto, 1.25fr, 1fr),
    align: left,
    stroke: (x: none, y: 0.5pt + base),
    inset: (x: 7pt, y: 3.6pt),
    fill: (_, y) => if y == 0 { track },
    table.header([*Analiza*], [*Status*], [*Kluczowy wynik*], [*Estymator*]),
    [H1: kryterium główne], [#st(("h1-crit-diff",))], [#c("h1-crit-diff")], [ΔLL, bootstrap klastrowy],
    [H1: udział wieku, słownik tagów], [#st(("h1-share-age",))], [#c("h1-share-age") · #c("h1-ratio-v1")], [ΔLL],
    [H2: macierz par płci], [#st(("h2-gap-F",))], [#c("h2-gap-F") / #c("h2-gap-M")], [stawki surowe],
    [H2: kierunek wieku], [#st(("h2-or-older-by-1",))], [#c("h2-or-older-by-1") / #c("h2-or-older-by-2plus")], [pooled, SE dwustronne],
    [H3a: bio, M1–M3], [#st(("h3a-m1",))], [#c("h3a-m1") / #c("h3a-m2") / #c("h3a-m3")], [GLMM / pooled / FE nadawcy],
    [H3a: S2a, S8], [#st(("h3a-s2a",))], [#c("h3a-s2a") · #c("h3a-s8-or-F") vs #c("h3a-s8-or-M")], [pooled logit],
    [H3a: M4 w obrębie odbiorcy], [#st(("h3a-m4-eligible",))], [niewykonalne: #c("h3a-m4-eligible") < #c("h3a-m4-threshold")], [—],
    [Graf (a): drabina M0–M3], [#status-chip("W", words: false)], [#c("g-step-m1-m3") (M3 vs M1)], [P1, bez CI],
    [Graf (b): nadwyżka matchów], [#st(("g-ratio",))], [#c("g-ratio")], [node bootstrap],
    [Graf (c): ligi pożądania], [wycofane], [—], [—],
  )
]

// Zapas Z2–Z6: pięć miejsc najbardziej narażonych na zarzut (RUBRIC_CHECK)
#let zarzut(n, title, zarzut, odp, dowod) = slide(
  n: n,
  section: "Zapas · zarzut",
  title: title,
  source: dowod,
)[
  #set text(size: 20pt)
  #grid(
    columns: (1fr, 1.25fr),
    gutter: 14pt,
    card("Zarzut", zarzut, stroke: (left: 4pt + muted)),
    card("Uczciwa odpowiedź", odp),
  )
]

#zarzut(
  "Z2",
  [Graf: wynik wstępny, bez niepewności, na niezweryfikowanym pliku],
  [Główna teza (skłonności węzłów) opiera się na wyniku bez CI i na pliku, którego haszu nie umiemy wskazać.],
  [Zgoda: wynik wstępny, bez CI i P2, na v0 o niezgodnym haszu. Nie przypisujemy poprawki po M1 strukturze gustów. Niezależna wskazówka na v1: wariancja efektu nadawcy w GLMM #c("h2-var-sender") (skala logitowa).],
  "docs/preprint/RUBRIC_CHECK.md #1; DISCREPANCIES.md D-06; reports/figures/captions.md (F1)",
)
#zarzut(
  "Z3",
  [H3a: wielkość związku, kontrola aktywności i M4],
  [Związek bio może być jakością lub aktywnością profilu, nie staranności bio.],
  [Tego nie wykluczamy. Po kontroli aktywności OR #c("h3a-activity-m2"), a w GLMM przedział obejmuje 1 (#c("h3a-activity-lme4")). M4 niewykonalne: #c("h3a-m4-eligible") z #c("h3a-m4-receivers") odbiorców przy progu #c("h3a-m4-threshold"). Mówimy: związek, nie efekt.],
  "docs/preprint/RUBRIC_CHECK.md #2; docs/h3a/audit-fixes-2026-11-09.md Z5",
)
#zarzut(
  "Z4",
  [Estymator główny wybrany po wyniku i wiele specyfikacji],
  [Stopnie swobody badacza: pooled wybrany po obejrzeniu wyników, brak korekty wielokrotności.],
  [Przyznajemy to wprost. Pooled daje konserwatywne przedziały; GLMM raportujemy obok jako inną skalę. Różnicy M2 i M3 (#c("h3a-m2") wobec #c("h3a-m3")) nie wyjaśniliśmy żadnym testem.],
  "docs/preprint/RUBRIC_CHECK.md #3; HUMAN_REVIEW.md #1, #11",
)
#zarzut(
  "Z5",
  [Instrument AI: jeden recenzent i słownik tagów],
  [Jeden recenzent, nie w pełni ślepy; specyfikacja zmieniana po wynikach, a wynik zależy od słownika.],
  [Zadanie B nie przeszło (#c("t2-b-weighted") wobec progu #c("t2-threshold")), więc kategorie to decyzje człowieka. Stosunek stylu życia do zainteresowań zmienia się ze słownikiem (#c("h1-ratio-v0") i #c("h1-ratio-v1")), dlatego uznajemy go za nierozstrzygnięty.],
  "docs/preprint/RUBRIC_CHECK.md #4; docs/tag-validation/decisions.md",
)
#zarzut(
  "Z6",
  [Wiek: sufit pasma, brak replikacji, mechanizm],
  [Niższa stawka dla starszych odbiorców może być artefaktem ekspozycji i składu próby.],
  [Możliwe. #c("d-share-1820") swipe'ów dotyczy profili 18–20, brak niezależnej replikacji, mechanizm nieznany. Opisujemy niższą stawkę dla starszych odbiorców, nie preferencję rówieśników.],
  "docs/preprint/RUBRIC_CHECK.md #5; reports/figures/captions.md (F3)",
)

// Zapas Z7: rozbieżności danych
#slide(
  n: "Z7",
  section: "Zapas · rozbieżności danych",
  title: [16 rozbieżności zapisaliśmy, nie rozstrzygnęliśmy po cichu],
  source: "docs/preprint/DISCREPANCIES.md (liczby i źródła przy każdej pozycji)",
)[
  #set text(size: 20pt)
  #set par(leading: 0.4em)
  #table(
    columns: (auto, 1fr, 1fr),
    align: left,
    stroke: (x: none, y: 0.5pt + base),
    inset: (x: 7pt, y: 4.2pt),
    fill: (_, y) => if y == 0 { track },
    table.header([*ID*], [*Rozbieżność*], [*W tekście*]),
    [D-01], [OR dla wieku zależy od próby], [wartości z kontrolami (F3)],
    [D-04], [dwie liczebności próby wieku], [jawnie przy każdej próbie],
    [D-05], [pary i matche grafu różnią się od karty M1], [liczby z cache grafu, v0],
    [D-06], [hasz pliku grafu bez dopasowania do v0 i v1], [graf: v0 niezweryfikowana],
    [D-07], [etykieta M1 w H3a w starym polu], [M1 z lme4, z adnotacją],
    [D-08], [liczba nadpisań mapowań tagów], [bez liczby w tekście],
    [D-10], [M4 zgodny z M1, nie identyczny], [wycofany],
    [D-11], [wariancja efektu nadawcy zależy od estymatora], [lme4 z audytu],
    [D-13], [błąd mapowania w analizie lig: podejrzewany], [wycofana, bonus z ostrzeżeniem],
    [D-16], [S8: status pre-rejestracji do potwierdzenia], [pre-rejestrowane z datą commita],
  )
]

// Zapas Z8: definicje scenariuszy wrażliwości H3a (S1-S8 i dodane po audycie)
#slide(
  n: "Z8",
  section: "Zapas · wrażliwość H3a",
  title: [Wrażliwość H3a: S1–S8 z góry, kolejne scenariusze po audycie],
  chips: chip-row(("h3a-s2a", "h3a-activity-m2")),
  source: "docs/prompts/h3a-notebook-prompt.md §8; docs/prompts/h3a-level3-prompt.md; docs/prompts/fix-h3a-prompt-v2.md (Z4, Z5)",
)[
  #set text(size: 20pt)
  #set par(leading: 0.4em)
  #grid(
    columns: (1.5fr, 1fr),
    gutter: 14pt,
    [
      #table(
        columns: (auto, 1fr),
        align: left,
        stroke: (x: none, y: 0.5pt + base),
        inset: (x: 7pt, y: 3.6pt),
        fill: (_, y) => if y == 0 { track },
        table.header([*ID*], [*Definicja*]),
        [S1], [nadawcy z co najmniej 10 swipe'ami, bez kont skrajnych (same prawe, same lewe)],
        [S2a], [tylko swipe'y z wersją profilu sprzed dnia swipe'a],
        [S2b], [cechy z bieżącego profilu na wszystkich swipe'ach],
        [S3], [z kontami z Hyderabadu],
        [S4], [kompletność profilu bez dwóch pól z możliwą wartością domyślną],
        [S5], [bio puste także poniżej 10 znaków],
        [S6], [surowa liczba tagów zamiast zmapowanej],
        [S7], [model rozszerzony o pasmo wieku odbiorcy i siedem pól stylu życia],
        [S8], [warstwy po płci nadawcy i test interakcji z bio],
      )
      #v(2pt)
      #text(size: 14pt, fill: muted)[Każdy scenariusz przechodzi przez M2 i M3; GLMM tylko dla S1, S3, S4, S7.]
    ],
    card("Dodane po audycie (post hoc)", [
      #bullets(
        [kontrola aktywności odbiorcy (jego swipe'y jako nadawcy; potencjalnie endogeniczna)],
        [wiek jak w H1],
        [słownik tagów v1],
        [odbiorcy ze stałym bio; bez zmiany statusu pusty–niepusty],
      )
    ]),
  )
]
