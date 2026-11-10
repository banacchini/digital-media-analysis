#import "../lib.typ": *

// Slajd 1: cel i teza
#slide(
  n: 1,
  section: "Cel i teza",
  title: [Prawy swipe wiąże się ze skłonnościami węzłów],
  source: "paper/preprint/main.tex, §1",
)[
  #set text(size: 20pt)
  #grid(
    columns: (1fr, 1fr),
    gutter: 14pt,
    card("Pytanie badawcze", [Co wiąże się z prawym swipe'em w aplikacji do szukania współlokatorów: skłonności węzłów, demografia pary, deklarowane dopasowanie, staranność bio?]),
    card("Hipotezy i strumień grafowy", [
      *H1* styl życia vs wiek i zainteresowania \
      *H2* płeć i wiek \
      *H3a* staranność bio \
      *Graf:* skłonności węzłów, wzajemność
    ]),
  )
  #v(6pt)
  #block(width: 100%, fill: ink, radius: 6pt, inset: 14pt)[
    #set text(fill: bg, size: 20pt)
    *Teza.* Prawe swipe'y wiążą się głównie ze skłonnościami węzłów. Z cech pary demografia przewyższa deklarowane dopasowanie, a staranność bio wiąże się z nim słabo. To zachowanie warunkowe na ekspozycji (G1), nie przyczyna i nie decyzja o najmie. Brak związku stylu życia po uwzględnieniu wieku to uzasadniony wynik negatywny.
  ]
  #v(8pt)
  #label("Mapa badań (kolejność prezentacji)")
  #v(3pt)
  #grid(
    columns: (1fr,) * 5,
    gutter: 8pt,
    ..(
      ("1", "Skłonności węzłów", "graf"),
      ("2", "Wzajemność", "graf"),
      ("3", "Płeć i wiek", "H2"),
      ("4", "Styl życia", "H1"),
      ("5", "Staranność bio", "H3a"),
    ).map(m => block(width: 100%, fill: track, radius: 6pt, inset: 9pt)[
      #text(size: 14pt, fill: accent, weight: "bold")[#m.at(0) · #m.at(2)] \
      #text(size: 20pt)[#m.at(1)]
    ]),
  )
]
