// Prezentacja M2, wariant minimalny. Kompilacja: typst compile --root . deck/minimal/main.typ deck/minimal/main.pdf
#import "lib.typ": *

#set page(width: 33.867cm, height: 19.05cm, margin: (x: 2.2cm, top: 1.7cm, bottom: 1.3cm), fill: bg)
#set text(font: body-font, size: fs, fill: ink, lang: "pl")
#set par(leading: 0.55em, spacing: 0.7em)

#include "sections/01-cel.typ"
#include "sections/02-dane.typ"
#include "sections/03-metodologia.typ"
#include "sections/04-graf.typ"
#include "sections/05-plec-wiek.typ"
#include "sections/06-styl-zycia.typ"
#include "sections/07-bio.typ"
#include "sections/08-zamkniecie.typ"
#include "sections/09-bonus-zapas.typ"
