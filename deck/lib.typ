// Szablon prezentacji M2 (wariant A: jasny, redakcyjny; ten sam co wykresy).
// Liczby wyłącznie przez helpery c / cci / cv / ver / chip-row (źródło: claims.json z rejestru twierdzeń).

#let claims = json("claims.json")

#let _get(id, k) = {
  assert(id in claims, message: "brak id w claims.json: " + id)
  claims.at(id).at(k)
}
#let c(id) = _get(id, "display")
#let cci(id) = _get(id, "ci")
#let cv(id) = _get(id, "value_ci")
#let ver(id) = _get(id, "wersja_danych")

// --- kolory ---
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

// --- chipy statusu i wersji danych ---
#let status-words = (
  K: "konfirmacyjne",
  PR: "pre-rejestrowane",
  PH: "post hoc",
  E: "eksploracyjne",
  W: "wstępne",
)

#let status-chip(label, words: true) = box(
  fill: ink,
  radius: 4pt,
  inset: (x: 6pt, y: 3pt),
  text(size: 12pt, fill: bg, weight: "bold")[#label]
    + if words { text(size: 12pt, fill: bg)[ #status-words.at(label, default: "")] },
)
#let _chip-data(v) = box(
  stroke: 1.2pt + ink,
  radius: 4pt,
  inset: (x: 8pt, y: 3pt),
  text(size: 12pt, fill: ink)[dane #v],
)

// ids: id twierdzeń z rejestru; status/wersja pochodzą z claims.json.
// status: wymuszenie etykiety (np. "W" dla wyniku wstępnego); show-status: false dla slajdów bez wyniku.
#let chip-row(ids, status: none, show-status: true, data: true) = {
  let labs = if status != none { (status,) } else {
    ids.map(i => _get(i, "chip").split("/")).flatten().dedup()
  }
  let vers = ids.map(i => ver(i)).dedup().join(" / ")
  let items = if show-status { labs.map(status-chip) } else { () }
  if data { items.push(_chip-data(vers)) }
  items.join(h(6pt))
}

// --- elementy ---
#let label(t) = text(size: 12pt, fill: accent, weight: "bold", tracking: 0.6pt)[#upper(t)]

#let src(t) = text(size: 12pt, fill: muted)[#t]

#let card(lbl, body, fill: track, stroke: none) = block(
  width: 100%,
  fill: fill,
  stroke: stroke,
  radius: 6pt,
  inset: (x: 9pt, y: 5pt),
)[
  #label(lbl)
  #v(2pt)
  #body
]

#let pill(t, fill: base, color: ink, size: 12pt) = box(
  fill: fill,
  radius: 4pt,
  inset: (x: 7pt, y: 4pt),
  text(size: size, fill: color)[#t],
)

#let bullets(..items) = list(marker: text(fill: accent)[•], spacing: 0.55em, ..items.pos())

// --- slajd bazowy ---
#let slide(n: none, section: "", title: [], source: none, chips: none, body) = page(
  header: [
    #grid(
      columns: (1fr, auto),
      align: (left + horizon, right + horizon),
      text(size: 12pt, fill: muted, tracking: 0.5pt)[#upper(section)],
      if chips != none { chips },
    )
  ],
  footer: [
    #grid(
      columns: (1fr, auto),
      align: (left + bottom, right + bottom),
      if source != none { src[Źródło: #source] },
      text(size: 12pt, fill: muted)[#n],
    )
  ],
)[
  #block(text(font: head-font, size: 30pt, weight: "bold", fill: ink)[#par(leading: 0.38em, title)])
  #v(6pt)
  #block(width: 100%, height: 1fr)[#align(horizon)[
    #block(width: 100%)[#set align(top + left)
      #body
    ]
  ]]
]

// --- wykres ---
#let _local-charts = ("F2_s3",) // przeformułowane etykiety: deck/assets (scripts/build_deck_assets.py)
#let chart(name, w: 82%) = align(center, image((if name in _local-charts { "/deck/assets/" } else { "/reports/figures/typst/chart/" }) + name + ".svg", width: w))

// --- wzorzec modułu: jak badamy ---
#let modul-metoda(
  n: none,
  modul: "",
  title: [],
  pytanie: [],
  zmienne: [],
  zabezp: [],
  status: [],
  poprawnie: [],
  slabosc: [],
  dowod: [],
  chips: none,
  source: none,
) = slide(
  n: n,
  section: modul + " · jak badamy",
  title: title,
  chips: chips,
  source: source,
)[
  #set text(size: 18pt)
  #set par(leading: 0.5em)
  #grid(
    columns: (1fr, 1fr),
    gutter: 9pt,
    grid.cell(colspan: 2, card("Pytanie", pytanie)),
    card("Zmienne i model", zmienne),
    card("Zabezpieczenia", zabezp),
    card("Status i kryterium", status),
    block(
      width: 100%,
      fill: track,
      radius: 6pt,
      inset: (x: 9pt, y: 5pt),
      stroke: (left: 4pt + accent),
    )[
      #label("Poprawnie")
      #v(2pt)
      #poprawnie
      #text(size: 12pt, fill: muted)[ Dowód: #dowod]
      #v(3pt)
      #label("Słabość")
      #v(2pt)
      #slabosc
    ],
  )
]

// --- wzorzec modułu: co wyszło ---
// steps: tablica (fig: "F1_s1", note: [...]); wszystkie kroki poza ostatnim pokazują tylko notkę kroku.
#let modul-wynik(
  n: none,
  modul: "",
  title: [],
  steps: (),
  jak: [],
  nie: [],
  chips: none,
  source: none,
  w: 82%,
  extra: none,
  side: none,
) = {
  for (i, st) in steps.enumerate() {
    let last = i == steps.len() - 1
    slide(
      n: n,
      section: modul + " · co wyszło" + if steps.len() > 1 { " · krok " + str(i + 1) + "/" + str(steps.len()) } else { "" },
      title: title,
      chips: chips,
      source: source,
    )[
      #set text(size: 18pt)
      #set par(leading: 0.5em)
      #if last and side != none {
        grid(columns: (w, 1fr), gutter: 10pt, align: horizon, chart(st.fig, w: 100%), side)
      } else {
        chart(st.fig, w: st.at("w", default: w))
      }
      #v(4pt)
      #if last {
        grid(
          columns: (1fr, 1fr),
          gutter: 10pt,
          card("Jak to policzyliśmy", jak),
          card("Czego to nie znaczy", nie, stroke: (left: 4pt + muted)),
        )
        if extra != none { v(5pt); extra }
      } else {
        card("Krok " + str(i + 1), st.note)
      }
    ]
  }
}

// chipy statusu (bez wersji) dla tabel podsumowujących
#let chips-of(ids) = ids.map(i => _get(i, "chip").split("/")).flatten().dedup().map(l => status-chip(l, words: false)).join(h(4pt))
