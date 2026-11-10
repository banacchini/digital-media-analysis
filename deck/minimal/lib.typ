// Wariant minimalny: mniej tekstu, mniejsze fonty, bez wypełnionych kart. Ten sam rejestr liczb (../claims.json).
#let claims = json("../claims.json")

#let _get(id, k) = {
  assert(id in claims, message: "brak id w claims.json: " + id)
  claims.at(id).at(k)
}
#let c(id) = _get(id, "display")
#let cci(id) = _get(id, "ci")
#let cv(id) = _get(id, "value_ci")
#let ver(id) = _get(id, "wersja_danych")

#let bg = rgb("#FBF7F2")
#let ink = rgb("#1B1530")
#let muted = rgb("#6B6480")
#let track = rgb("#EDE7F3")
#let base = rgb("#CFC6DD")
#let mid = rgb("#C9A6EE")
#let accent = rgb("#A247E3")
#let warn = rgb("#D9534F")

#let body-font = "Lato"
#let head-font = "C059"
#let fs = 17pt // treść
#let fsm = 12pt // drobny druk

#let status-words = (K: "konfirmacyjne", PR: "pre-rejestrowane", PH: "post hoc", E: "eksploracyjne", W: "wstępne")

#let status-chip(label, words: true) = box(
  fill: ink,
  radius: 3pt,
  inset: (x: 6pt, y: 3pt),
  text(size: fsm, fill: bg, weight: "bold")[#label]
    + if words { text(size: fsm, fill: bg)[ #status-words.at(label, default: "")] },
)
#let _chip-data(v) = box(stroke: 1pt + ink, radius: 3pt, inset: (x: 6pt, y: 2.5pt), text(size: fsm)[dane #v])

#let chip-row(ids, status: none, show-status: true, data: true) = {
  let labs = if status != none { (status,) } else { ids.map(i => _get(i, "chip").split("/")).flatten().dedup() }
  let vers = ids.map(i => ver(i)).dedup().join(" / ")
  let items = if show-status { labs.map(status-chip) } else { () }
  if data { items.push(_chip-data(vers)) }
  items.join(h(5pt))
}
#let chips-of(ids) = ids.map(i => _get(i, "chip").split("/")).flatten().dedup().map(l => status-chip(l, words: false)).join(h(4pt))

#let label(t) = text(size: fsm, fill: accent, weight: "bold", tracking: 0.8pt)[#upper(t)]
#let src(t) = text(size: fsm, fill: muted)[#t]

// karta w wersji minimalnej: etykieta + tekst, bez tła; stroke: lewa cienka linia
#let card(lbl, body, fill: none, stroke: none) = block(width: 100%, inset: (left: if stroke != none { 9pt } else { 0pt }, y: 2pt), stroke: if stroke != none { (left: 1.5pt + muted) })[
  #label(lbl)
  #v(1pt)
  #body
]
#let pill(t, fill: base, color: ink, size: 12pt) = box(fill: track, radius: 3pt, inset: (x: 5pt, y: 3pt), text(size: size, fill: color)[#t])
#let bullets(..items) = list(marker: text(fill: accent)[•], spacing: 0.5em, ..items.pos())
#let rule() = line(length: 100%, stroke: 0.6pt + base)

#let slide(n: none, section: "", title: [], source: none, chips: none, body) = page(
  header: grid(
    columns: (1fr, auto),
    align: (left + horizon, right + horizon),
    text(size: fsm, fill: muted, tracking: 0.6pt)[#upper(section)],
    if chips != none { chips },
  ),
  footer: grid(
    columns: (1fr, auto),
    align: (left + bottom, right + bottom),
    if source != none { src[#source] },
    text(size: fsm, fill: muted)[#n],
  ),
)[
  #block(text(font: head-font, size: 28pt, weight: "bold")[#par(leading: 0.38em, title)])
  #v(10pt)
  #block(width: 100%, height: 1fr)[#align(horizon)[
    #block(width: 100%)[#set align(top + left)
      #body
    ]
  ]]
]

#let _local-charts = ("F2_s3",) // przeformułowane etykiety: deck/assets (scripts/build_deck_assets.py)
#let chart(name, w: 74%) = align(center, image((if name in _local-charts { "/deck/assets/" } else { "/reports/figures/typst/chart/" }) + name + ".svg", width: w))

// jak badamy: pięć wierszy "etykieta | tekst", cienkie linie
#let modul-metoda(
  n: none, modul: "", title: [], pytanie: [], zmienne: [], zabezp: [], status: [],
  poprawnie: [], slabosc: [], dowod: [], chips: none, source: none,
) = slide(n: n, section: modul + " · jak badamy", title: title, chips: chips, source: source)[
  #set text(size: fs)
  #set par(leading: 0.5em)
  #let row(l, b) = (label(l), b)
  #grid(
    columns: (4.6cm, 1fr),
    row-gutter: 11pt,
    column-gutter: 12pt,
    stroke: (x, y) => if x == 1 or x == 0 { (top: 0.6pt + base) },
    inset: (y: 9pt),
    ..row("Pytanie", pytanie),
    ..row("Zmienne i model", zmienne),
    ..row("Zabezpieczenia", zabezp),
    ..row("Status", status),
    ..row("Poprawnie", [#poprawnie #text(size: fsm, fill: muted)[ Dowód: #dowod]]),
    ..row("Słabość", slabosc),
  )
]

// co wyszło: wykres + dwa krótkie akapity bez ramek
#let modul-wynik(
  n: none, modul: "", title: [], steps: (), jak: [], nie: [], chips: none, source: none,
  w: 74%, extra: none, side: none,
) = {
  for (i, st) in steps.enumerate() {
    let last = i == steps.len() - 1
    slide(
      n: n,
      section: modul + " · co wyszło" + if steps.len() > 1 { " · krok " + str(i + 1) + "/" + str(steps.len()) } else { "" },
      title: title, chips: chips, source: source,
    )[
      #set text(size: fs)
      #set par(leading: 0.5em)
      #if last and side != none {
        grid(columns: (w, 1fr), gutter: 12pt, align: horizon, chart(st.fig, w: 100%), side)
      } else {
        chart(st.fig, w: st.at("w", default: w))
      }
      #v(6pt)
      #if last {
        grid(columns: (1fr, 1fr), gutter: 24pt, card("Jak to policzyliśmy", jak), card("Czego to nie znaczy", nie, stroke: true))
      } else {
        card("Krok " + str(i + 1), st.note)
      }
    ]
  }
}
