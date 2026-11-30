# ruff: noqa: E501
"""Slide figures for Typst (SVG, viewBox 1600x900, cumulative steps ``F{n}_s{k}.svg``).

Read-only: numbers come from the figure modules' loaders (cache/JSON) and from
`reports/h1/rebase/blocks_vi.csv`. Derived values (differences, ratios, shares, dot counts) are
computed here, saved to ``data/F{n}_slides.json`` and covered by the number checks.
"""

from __future__ import annotations

import base64
import csv
import struct

from . import f1_ladder, f2_sex, f3_age, f5_bio, f6_reciprocity
from . import slides_style as ss
from . import style as st

PL = ss.num
SEP = " "


def _int(x: float) -> str:
    return st.pl_int(x).replace(" ", " ")


# ----------------------------------------------------------------------------- loaders
def load_F1() -> dict:
    b = f1_ladder.load()
    v = b["values"]
    drops = {k: v["naive"] - v[k] for k in ("M0", "M1", "M2", "M3")}
    return {
        "naive": v["naive"],
        "drops": drops,
        "ratio_m1_vs_m0": drops["M1"] / drops["M0"],
        "n": b["n"],
        "protocol": b["protocol"],
        "data_version": b["data_version"],
        "ci": b["ci"],
        "derived": "spadek = logLoss naiwnego − logLoss modelu; iloraz = spadek M1 / spadek M0 (obliczone)",
    }


def load_F2() -> dict:
    b = f2_sex.load()
    cells = b["cells"]
    return {
        "cells": cells,
        "dots": {k: int(round(c["rate_pct"])) for k, c in cells.items()},
        "gaps_pp": b["gaps_pp"],
        "n_swipes_FM": b["n_swipes_FM"],
        "n_swipes_O_excluded": b["n_swipes_O_excluded"],
        "data_version": b["data_version"],
        "status": b["status"],
        "derived": "kropki = stawka zaokrąglona do pełnych na 100; luka = F − M odbiorcy (różnica punktowa)",
    }


def load_F3() -> dict:
    from . import sources as src

    m = src.h2("z2_matrix")
    bands = f3_age.BANDS
    cells = []
    for sb in bands:
        for rb in bands:
            r = m[(m.sender_band == sb) & (m.receiver_band == rb)].iloc[0]
            masked = bool(r.suppressed) or st.mask_small(r.n) or st.mask_small(r.k)
            cells.append(
                {
                    "sender_band": sb,
                    "receiver_band": rb,
                    "n": int(r.n),
                    "k": int(r.k),
                    "rate_pct": None if masked else float(r.rate * 100),
                    "masked": masked,
                }
            )
    n_total = int(m["n"].sum())
    n_recv_1820 = int(m[m.receiver_band == "18-20"]["n"].sum())
    base = f3_age.load()
    return {
        "bands": bands,
        "cells": cells,
        "n_swipes_matrix": n_total,
        "share_swipes_to_1820_pct": n_recv_1820 / n_total * 100,
        "panel_a_row": base["panel_a"]["rows"],
        "or_controls": base["panel_b"]["rows"],
        "n_controls": base["panel_b"]["n"],
        "estimator": base["panel_b"]["estimator"],
        "data_version": base["data_version"],
        "status": base["status"],
        "derived": "udział = swipe'y do odbiorców 18–20 / wszystkie swipe'y w macierzy (swipe'y, nie unikalne profile)",
    }


def load_F5() -> dict:
    b = f5_bio.load()
    order = ["S1", "S2a", "S2b", "S3", "S4", "S5", "S6", "S7", "Z5_activity", "Z5_age_h1_activity"]
    by = {r["spec"]: r for r in b["sens"]}
    return {
        "ame_pp": b["ame_pp"],
        "margin_pp": 1.5,
        "margin_pp_source": "wartość ze specyfikacji zadania A3; brak w cache (GAPS)",
        "margin_or": b["margin_or"],
        "m2": b["sens_baseline_M2"],
        "sens": [by[s] for s in order],
        "n": b["n"],
        "data_version": b["data_version"],
        "status": b["status"],
    }


def load_F6() -> dict:
    b = f6_reciprocity.load()
    per1000 = {
        "expected": b["expected"] / b["n_pairs"] * 1000,
        "observed": b["observed"] / b["n_pairs"] * 1000,
    }
    return {
        "n_pairs": b["n_pairs"],
        "observed": b["observed"],
        "expected": b["expected"],
        "per1000": per1000,
        "dots": {k: int(round(v)) for k, v in per1000.items()},
        "expected_share_pct": b["expected_share_pct"],
        "observed_share_pct": b["observed_share_pct"],
        "ratio": b["ratio"],
        "ratio_lo": b["ratio_lo"],
        "ratio_hi": b["ratio_hi"],
        "ci": b["ci"],
        "data_version": b["data_version"],
        "status": b["status"],
        "derived": "kropki = (matche / pary) × 1000, zaokrąglone do pełnych",
    }


def load_F7() -> dict:
    path = st.REPO / "reports" / "h1" / "rebase" / "blocks_vi.csv"
    rows = list(csv.DictReader(path.open(encoding="utf-8")))

    def pick(q, d):
        return next(r for r in rows if r["quantity"] == q and r["definition"] == d)

    dll = {
        k: float(pick(f"dll: {k}", "mean")["estimate"]) for k in ("age", "lifestyle", "interests")
    }
    tot = sum(dll.values())
    diff = pick("diff: lifestyle - age+interests", "first")
    n_h1 = f3_age.load()["panel_b"]["n_h1_sample"]
    return {
        "dll_mean": dll,
        "share_pct": {k: v / tot * 100 for k, v in dll.items()},
        "diff": {
            "est": float(diff["estimate"]),
            "lo": float(diff["ci_low"]),
            "hi": float(diff["ci_high"]),
            "definition": "first",
        },
        "n": n_h1,
        "status": "konfirmacyjne (kryterium główne H1)",
        "scenario": "vi",
        "source": "reports/h1/rebase/blocks_vi.csv",
        "derived": "udział = ΔLL bloku (definicja mean) / suma ΔLL trzech bloków",
    }


LOADERS = {
    "F1": load_F1,
    "F2": load_F2,
    "F3": load_F3,
    "F5": load_F5,
    "F6": load_F6,
    "F7": load_F7,
}


# ----------------------------------------------------------------------------- helpers
def _lerp(c1: str, c2: str, t: float) -> str:
    a = [int(c1[i : i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i : i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02X}" for x, y in zip(a, b, strict=True))


def _dots(s: ss.Svg, x0, y0, cols, rows, pitch, r, filled: list[tuple[int, str]], empty="#E0D7EB"):
    """Dot table filled row-major from the top-left. ``filled`` = [(count, colour), ...]."""
    colours = []
    for n, c in filled:
        colours += [c] * n
    for i in range(cols * rows):
        full = i < len(colours)
        c = colours[i] if full else empty
        s.circle(
            x0 + (i % cols) * pitch + pitch / 2,
            y0 + (i // cols) * pitch + pitch / 2,
            r + 0.5 if full else r * 0.62,
            c,
        )


# ----------------------------------------------------------------------------- F1
def draw_F1(d: dict, step: int) -> str:
    s = ss.new()
    s.headline("Prawy swipe przewidują propensje węzłów, nie cechy pary")
    s.text(
        ss.MARGIN_X,
        232,
        f"Skok logLoss względem zgadywania ({PL(d['naive'], 3)}); dłuższy słupek = lepsze dopasowanie",
        ss.T_TEXT,
        ss.MUTED,
    )
    rows = [
        ("M0", "cechy pary", ss.BASE),
        ("M1", "+ propensje węzłów", ss.ACCENT),
        ("M2", "+ interakcje", ss.MID),
        ("M3", "+ LightGCN", ss.MID),
    ]
    x0, scale, h, y0, pitch = 560, 2000.0, 64, 300, 110
    for i, (k, lab, col) in enumerate(rows):
        visible = (step >= 3) or (step == 2 and i <= 1) or (step == 1 and i == 0)
        y = y0 + i * pitch
        if not visible:
            continue
        hi = k == "M1"
        s.text(ss.MARGIN_X, y + 44, lab, ss.T_TEXT + 2, ss.INK, weight=700 if hi else 400)
        w = d["drops"][k] * scale
        s.rect(x0, y, w, h, col, rx=6)
        s.text(
            x0 + w + 18,
            y + 46,
            PL(d["drops"][k], 3),
            40,
            ss.ACCENT if hi else ss.INK,
            weight=700 if hi else 400,
        )
    if step >= 2:
        s.text(1370, 500, f"{d['ratio_m1_vs_m0']:.0f}×", ss.T_HERO, ss.ACCENT, "middle", 800)
        s.block(
            1370,
            570,
            "większy skok logLoss niż przy cechach pary",
            ss.T_TEXT,
            330,
            ss.INK,
            anchor="middle",
        )
    s.footer(
        f"Protokół P1 (transduktywny, znani nadawcy), N = {_int(d['n'])}, bez przedziałów ufności. "
        "Status: wstępny, eksploracyjny. Dane v0 (wersja niezweryfikowana). "
        "Skok logLoss to nie trafność dla nowego użytkownika; propensje to stałe skłonności węzłów (kto swipe'uje, kogo się pokazuje). "
        f"Iloraz obliczony ze skoków logLoss."
    )
    return s.render()


# ----------------------------------------------------------------------------- F2
def draw_F2(d: dict, step: int) -> str:
    s = ss.new()
    s.headline("Profile kobiet dostają wyższą stawkę prawych swipe'ów od obu grup nadawców")
    s.text(ss.MARGIN_X, 232, "Na 100 swipe'ów, zaokrąglone do pełnych kropek", ss.T_TEXT, ss.MUTED)
    pitch, r = 24, 8.6
    gx = {"F->F": 70, "F->M": 330, "M->F": 640, "M->M": 900}
    names = {"F->F": "do kobiet", "F->M": "do mężczyzn", "M->F": "do kobiet", "M->M": "do mężczyzn"}
    gy = 360
    groups = [("F", 70, 1), ("M", 640, 2)]
    for sender, xg, st_ in groups:
        if step < st_:
            continue
        s.text(
            xg,
            305,
            "Pisze kobieta" if sender == "F" else "Pisze mężczyzna",
            ss.T_TEXT,
            ss.INK,
            weight=700,
        )
        for recv in ("F", "M"):
            key = f"{sender}->{recv}"
            c = d["cells"][key]
            women = recv == "F"
            col = ss.ACCENT if women else ss.BASE
            x = gx[key]
            s.text(x, gy - 18, names[key], ss.T_SMALL, ss.MUTED)
            _dots(s, x, gy, 10, 10, pitch, r, [(d["dots"][key], col)])
            s.text(
                x,
                gy + 240 + 62,
                f"{PL(c['rate_pct'], 1)}%",
                64,
                ss.ACCENT if women else ss.INK,
                weight=700,
            )
            s.text(
                x,
                gy + 240 + 100,
                f"[{PL(c['ci_lo_pct'])}; {PL(c['ci_hi_pct'])}]",
                ss.T_SMALL,
                ss.MUTED,
            )
    if step >= 3:
        gap_f, gap_m = d["gaps_pp"]["F"], d["gaps_pp"]["M"]
        s.text(1350, 480, PL(gap_f, 1), ss.T_HERO, ss.ACCENT, "middle", 800)
        s.block(
            1350, 535, "p.p. różnicy u nadawców-kobiet", ss.T_SMALL, 340, ss.INK, anchor="middle"
        )
        s.block(
            1350,
            620,
            f"{PL(gap_m, 1)} p.p. u nadawców-mężczyzn",
            ss.T_TEXT,
            340,
            ss.INK,
            weight=700,
            anchor="middle",
        )
        s.text(1350, 710, "(różnice punktowe, bez CI)", ss.T_SMALL, ss.MUTED, "middle")
    s.footer(
        f"N = {_int(d['n_swipes_FM'])} swipe'ów (płeć O poza figurą: {_int(d['n_swipes_O_excluded'])}). "
        "Stawka = prawe / wszystkie swipe'y; w nawiasie 95% CI (bootstrap po nadawcach). "
        "Status: eksploracyjne. Dane v1. To zachowanie warunkowe na ekspozycji (feed), nie wskazanie, czyje profile są chciane."
    )
    return s.render()


# ----------------------------------------------------------------------------- F3
def draw_F3(d: dict, step: int) -> str:
    s = ss.new()
    s.headline("Im starszy odbiorca względem nadawcy 18–20, tym niższa stawka prawych swipe'ów")
    bands = d["bands"]
    lab = {"18-20": "18–20", "21-23": "21–23", "24-26": "24–26", "27+": "27+"}
    cx0, cy0, cw, chh, gap = 250, 330, 128, 96, 6
    s.text(cx0, 245, "Pasmo odbiorcy →", ss.T_SMALL, ss.MUTED)
    s.text(cx0 - 20, 305, "Nadawca", ss.T_SMALL, ss.MUTED, "end")
    for j, b in enumerate(bands):
        s.text(cx0 + j * (cw + gap) + cw / 2, 305, lab[b], ss.T_SMALL, ss.MUTED, "middle")
    rates = [c["rate_pct"] for c in d["cells"] if c["rate_pct"] is not None]
    rmax = max(rates)
    for i, sb in enumerate(bands):
        y = cy0 + i * (chh + gap)
        shown = step >= 2 or i == 0
        s.text(cx0 - 20, y + 62, lab[sb], ss.T_TEXT, ss.INK, "end", 700 if i == 0 else 400)
        for j, rb in enumerate(bands):
            c = next(c for c in d["cells"] if c["sender_band"] == sb and c["receiver_band"] == rb)
            x = cx0 + j * (cw + gap)
            if not shown:
                s.rect(x, y, cw, chh, ss.TRACK, rx=6, opacity=0.5)
                continue
            if c["masked"]:
                s.rect(x, y, cw, chh, ss.BG, rx=6, stroke=ss.BASE, sw=2)
                s.text(x + cw / 2, y + 62, "n<5", ss.T_SMALL, ss.MUTED, "middle")
                continue
            t = c["rate_pct"] / rmax
            s.rect(x, y, cw, chh, _lerp(ss.TRACK, ss.ACCENT, t), rx=6)
            s.text(
                x + cw / 2,
                y + 62,
                f"{PL(c['rate_pct'])}%",
                ss.T_TEXT,
                "#FFFFFF" if t > 0.55 else ss.INK,
                "middle",
                700,
            )
    s.rect(
        cx0 - 5, cy0 - 5, 4 * (cw + gap) - gap + 10, chh + 10, "none", rx=10, stroke=ss.INK, sw=5
    )
    r = d["panel_a_row"]
    tx = 900
    s.text(tx, 430, f"{PL(r[3]['rate_pct'])}%", ss.T_HERO, ss.ACCENT, weight=800)
    s.block(
        tx,
        485,
        "prawych swipe'ów z 18–20 do odbiorców starszych o 3 pasma (27+)",
        ss.T_TEXT,
        640,
        ss.INK,
    )
    s.block(
        tx,
        565,
        f"wobec {PL(r[0]['rate_pct'])}% do tego samego pasma (18–20)",
        ss.T_TEXT,
        640,
        ss.MUTED,
    )
    if step >= 3:
        s.block(
            tx,
            640,
            f"{PL(d['share_swipes_to_1820_pct'], 0)}% swipe'ów dotyczy profili 18–20 (sufit): obraz to głównie nadawcy 18–20.",
            ss.T_TEXT,
            640,
            ss.INK,
            weight=700,
        )
    o = {x["term"]: x for x in d["or_controls"]}
    s.footer(
        f"OR z kontrolami (para płci, miasto): starszy o 1 pasmo {PL(o['older_by_1']['or'], 2)}, o 2+ {PL(o['older_by_2plus']['or'], 2)}, "
        f"młodszy o 1 {PL(o['younger_by_1']['or'], 2)} (pooled logit, SE klastrowane dwustronnie). N = {_int(d['n_controls'])}. "
        "Post hoc (audyt), dane v1. Kierunek różnicy, nie podobieństwo wieku; młodszych odbiorców brak."
    )
    return s.render()


# ----------------------------------------------------------------------------- F5
def draw_F5(d: dict, step: int) -> str:
    s = ss.new()
    s.headline("Staranne bio wiąże się z wyższą stawką, ale wielkość związku jest niepewna")
    a = d["ame_pp"]
    s.text(
        ss.MARGIN_X,
        340,
        PL(a["est"], 1, sign=True).replace("+", "+"),
        ss.T_HERO,
        ss.ACCENT,
        weight=800,
    )
    s.text(500, 340, "p.p.", 64, ss.ACCENT, weight=700)
    s.block(
        ss.MARGIN_X,
        395,
        "średnia różnica stawki (AME, M2) dla niepustego bio",
        ss.T_TEXT,
        640,
        ss.INK,
    )
    ax0, ax1, lo, hi = 880, 1520, -3.0, 5.0
    X = lambda v: ax0 + (v - lo) / (hi - lo) * (ax1 - ax0)  # noqa: E731
    ya = 300
    if step >= 2:
        m = d["margin_pp"]
        s.rect(X(-m), ya - 60, X(m) - X(-m), 120, ss.TRACK, rx=6)
        s.text(X(0), ya - 74, f"pomijalne ±{PL(m)} p.p.", ss.T_SMALL, ss.MUTED, "middle")
    s.line(X(0), ya - 60, X(0), ya + 60, ss.MUTED, 2)
    s.line(X(a["lo"]), ya, X(a["hi"]), ya, ss.ACCENT, 10)
    s.circle(X(a["est"]), ya, 17, ss.ACCENT)
    s.text(X(a["lo"]), ya + 62, PL(a["lo"]), ss.T_SMALL, ss.INK, "middle")
    s.text(X(a["hi"]), ya + 62, PL(a["hi"]), ss.T_SMALL, ss.INK, "middle")
    s.text(X(0), ya + 100, "0", ss.T_SMALL, ss.MUTED, "middle")
    s.text(ax1, ya + 100, "p.p., 95% CI", ss.T_SMALL, ss.MUTED, "end")
    if step >= 3:
        s.text(
            ss.MARGIN_X,
            475,
            "Wrażliwość M2 (OR, 95% CI); pasmo = margines pomijalności",
            ss.T_SMALL,
            ss.MUTED,
        )
        names = {"Z5_activity": "+ aktywność", "Z5_age_h1_activity": "+ wiek, aktywność"}
        hl = {"S2a", "Z5_activity"}
        olo, ohi = 0.90, 1.26
        for idx, r in enumerate(d["sens"]):
            col_i, row_i = divmod(idx, 5)
            lx = 80 if col_i == 0 else 800
            bx0, bx1 = lx + 270, lx + 270 + 370
            ox = lambda v, bx0=bx0, bx1=bx1: bx0 + (v - olo) / (ohi - olo) * (bx1 - bx0)  # noqa: E731
            y = 525 + row_i * 42
            emph = r["spec"] in hl
            s.rect(
                ox(d["margin_or"][0]),
                y - 19,
                ox(d["margin_or"][1]) - ox(d["margin_or"][0]),
                38,
                ss.TRACK,
            )
            s.line(ox(1.0), y - 20, ox(1.0), y + 20, ss.MUTED, 2)
            s.text(
                lx,
                y + 11,
                names.get(r["spec"], r["spec"]),
                ss.T_SMALL,
                ss.ACCENT if emph else ss.INK,
                weight=700 if emph else 400,
            )
            c = ss.ACCENT if emph else ss.BASE
            s.line(ox(r["lo"]), y, ox(r["hi"]), y, c, 6)
            s.circle(ox(r["or"]), y, 10, c)
            if row_i == 4:
                s.text(ox(1.0), y + 46, "1", ss.T_SMALL, ss.MUTED, "middle")
                s.text(ox(1.2), y + 46, "1,2", ss.T_SMALL, ss.MUTED, "middle")
    s.footer(
        f"N = {_int(d['n'])}. M2: pooled logit, SE klastrowane dwustronnie. „Potwierdzony” = różny od zera; wielkość niepewna względem marginesu. "
        "Związek, nie efekt. Pre-rejestrowane (S1–S7); aktywność post hoc. Dane v1. Margines ±1,5 p.p. wg specyfikacji, nie z cache."
    )
    return s.render()


# ----------------------------------------------------------------------------- F6
def draw_F6(d: dict, step: int) -> str:
    s = ss.new()
    s.headline("Matchów jest więcej, niż wynika z samych propensji")
    s.text(ss.MARGIN_X, 232, "Na 1000 par, zaokrąglone do pełnych kropek", ss.T_TEXT, ss.MUTED)
    pitch, r = 11, 4.6
    ex, ob = d["dots"]["expected"], d["dots"]["observed"]
    xs = {"e": 80, "o": 580}
    y0 = 330
    s.text(xs["e"], 305, "Oczekiwane (z propensji)", ss.T_TEXT, ss.INK, weight=700)
    _dots(s, xs["e"], y0, 40, 25, pitch, r, [(ex, ss.BASE if step < 3 else ss.BASE)])
    s.text(xs["e"], y0 + 275 + 62, f"{PL(d['expected_share_pct'])}% par", 56, ss.INK, weight=700)
    s.text(
        xs["e"],
        y0 + 275 + 100,
        f"{PL(d['expected'], 1)} z {_int(d['n_pairs'])} par",
        ss.T_SMALL,
        ss.MUTED,
    )
    if step >= 2:
        s.text(xs["o"], 305, "Obserwowane", ss.T_TEXT, ss.INK, weight=700)
        _dots(s, xs["o"], y0, 40, 25, pitch, r, [(ex, ss.BASE), (ob - ex, ss.ACCENT)])
        s.text(
            xs["o"], y0 + 275 + 62, f"{PL(d['observed_share_pct'])}% par", 56, ss.ACCENT, weight=700
        )
        s.text(
            xs["o"],
            y0 + 275 + 100,
            f"{_int(d['observed'])} z {_int(d['n_pairs'])} par",
            ss.T_SMALL,
            ss.MUTED,
        )
    if step >= 3:
        s.text(1310, 480, f"{PL(d['ratio'], 2)}×", ss.T_HERO, ss.ACCENT, "middle", 800)
        s.text(1310, 540, "obserwowane / oczekiwane", ss.T_SMALL, ss.INK, "middle")
        s.text(
            1310,
            590,
            f"[{PL(d['ratio_lo'], 2)}; {PL(d['ratio_hi'], 2)}]",
            ss.T_TEXT,
            ss.INK,
            "middle",
            700,
        )
        s.text(1310, 635, "node bootstrap, eksploracyjne", ss.T_SMALL, ss.MUTED, "middle")
    s.footer(
        "CI nie obejmuje niepewności p̂; kalibracja p̂ niesprawdzona. Cztery niedyferencjonowane wyjaśnienia: wspólny gust, feed, kalibracja, selekcja par. "
        "Nie wskazuje wzajemności jako przyczyny. Status: eksploracyjne, dane v0 (wersja niezweryfikowana)."
    )
    return s.render()


# ----------------------------------------------------------------------------- F7
def draw_F7(d: dict, step: int) -> str:
    s = ss.new()
    s.headline("Prawie cały przyrost dopasowania pochodzi z wieku, nie ze stylu życia")
    sh = d["share_pct"]
    s.text(ss.MARGIN_X, 370, f"{PL(sh['age'])}%", ss.T_HERO, ss.ACCENT, weight=800)
    s.text(660, 370, "przyrostu dopasowania to wiek", ss.T_TEXT + 6, ss.INK)
    x0, x1, y, h = ss.MARGIN_X, ss.W - ss.MARGIN_X, 410, 110
    tw = x1 - x0
    s.rect(x0, y, tw, h, ss.TRACK, rx=8)
    wa = tw * sh["age"] / 100
    s.rect(x0, y, wa, h, ss.ACCENT, rx=8)
    s.text(x0 + 24, y + 72, "wiek", 44, "#FFFFFF", weight=700)
    if step >= 2:
        wl = tw * sh["lifestyle"] / 100
        wi = tw * sh["interests"] / 100
        s.rect(x0 + wa + 3, y, wl - 3, h, ss.BASE)
        s.rect(x0 + wa + wl + 3, y, wi - 3, h, ss.MID, rx=0)
        cl = x0 + wa + wl / 2
        ci = x0 + wa + wl + wi / 2
        s.line(cl, y + h, cl, y + h + 40, ss.MUTED, 2)
        s.text(cl + 14, y + h + 62, f"styl życia {PL(sh['lifestyle'])}%", ss.T_TEXT, ss.INK, "end")
        s.line(ci, y + h, ci, y + h + 100, ss.MUTED, 2)
        s.text(
            ci + 4, y + h + 122, f"zainteresowania {PL(sh['interests'])}%", ss.T_TEXT, ss.INK, "end"
        )
    s.text(
        ss.MARGIN_X,
        740,
        "Udział w sumie przyrostów dopasowania (ΔLL), nie procent wyjaśnionej wariancji",
        ss.T_TEXT,
        ss.MUTED,
    )
    df = d["diff"]
    s.footer(
        f"Kryterium główne H1 niepotwierdzone: ΔLL(styl życia) − ΔLL(wiek + zainteresowania) = {PL(df['est'])} [{PL(df['lo'])}; {PL(df['hi'])}]. "
        f"N = {_int(d['n'])}, konfirmacyjne. Udziały z definicji „mean”, różnica z „first”; analiza reports/h1/rebase, scenariusz vi. Bez interpretacji przyczynowej."
    )
    return s.render()


DRAW = {
    "F1": (draw_F1, 3),
    "F2": (draw_F2, 3),
    "F3": (draw_F3, 3),
    "F5": (draw_F5, 3),
    "F6": (draw_F6, 3),
    "F7": (draw_F7, 2),
}


# ----------------------------------------------------------------------------- F4 POC
def draw_F4() -> str:
    png = st.REPO / "reports" / "graph" / "fig_league_reciprocate.png"
    raw = png.read_bytes()
    pw, ph = struct.unpack(">II", raw[16:24])
    s = ss.new()
    s.headline("Ciekawostka z toru badań: czy odwzajemnienie słabnie z różnicą pożądania?")
    iw = 760
    ih = iw * ph / pw
    ix, iy = ss.MARGIN_X, 250
    s.rect(ix - 8, iy - 8, iw + 16, ih + 16, "#FFFFFF", rx=8, stroke=ss.BASE, sw=3)
    b64 = base64.b64encode(raw).decode()
    s.add(
        f'<image x="{ix}" y="{iy}" width="{iw}" height="{ih:.1f}" preserveAspectRatio="xMidYMid meet" '
        f'href="data:image/png;base64,{b64}"/>'
    )
    s.rect(ix - 8, iy + ih + 24, iw + 16, 110, ss.WARN, rx=8)
    s.block(
        ix + 10,
        iy + ih + 62,
        "ROBOCZE: znany błąd mapowania indeksów, nie interpretujemy kształtu krzywej",
        ss.T_TEXT + 2,
        iw - 20,
        "#FFFFFF",
        700,
    )
    if ss.MODE != "chart":
        s.block(
            1000,
            300,
            "Pomysł: czy szansa, że B odwzajemni prawy swipe A, maleje wraz z różnicą pożądania obu osób (motyw z pracy Brucha i Newmana)?",
            ss.T_TEXT + 2,
            520,
            ss.INK,
        )
        s.block(
            1000,
            570,
            "Bez wniosków i bez liczb z krzywej; wykres pokazany w postaci z notebooka.",
            ss.T_TEXT,
            520,
            ss.MUTED,
        )
    s.footer(
        "Tylko slajd „ciekawostka z toru badań”, nigdy w preprincie. Status: eksploracyjne, robocze. Dane v0 (wersja niezweryfikowana)."
    )
    return s.render()


# ----------------------------------------------------------------------------- build
def build(figs: list[str] | None = None, mode: str = "slide") -> list:
    """Write full slides (``mode="slide"``) or chart-only SVGs (``mode="chart"``, under ``typst/chart/``)."""
    ss.MODE = mode
    out = []
    try:
        for fid, (fn, nsteps) in DRAW.items():
            if figs and fid not in figs:
                continue
            ss._current_fig = fid
            data = LOADERS[fid]()
            steps = [fn(data, k) for k in range(1, nsteps + 1)]
            out += ss.write(fid, steps)
            if mode == "slide":
                st.write_data(f"{fid}_slides", {"figure": fid, **data})
        if not figs or "F4" in figs:
            ss._current_fig = "F4"
            d = ss.OUT_DIR / "chart" if mode == "chart" else ss.OUT_DIR
            d.mkdir(parents=True, exist_ok=True)
            p = d / "F4_poc.svg"
            p.write_text(draw_F4())
            out.append(p)
    finally:
        ss.MODE = "slide"
    return out


def typst_preview() -> list:
    """Write `_test.typ` (all SVGs on 16:9 pages), compile to PDF and per-page PNG previews."""
    import subprocess

    svgs = sorted(ss.OUT_DIR.glob("F*_s*.svg")) + sorted(ss.OUT_DIR.glob("F4_poc.svg"))
    body = "\n".join(
        f'#image("{p.name}", width: 100%)' + ("\n#pagebreak()" if i < len(svgs) - 1 else "")
        for i, p in enumerate(svgs)
    )
    (ss.OUT_DIR / "_test.typ").write_text(
        '#set page(width: 33.867cm, height: 19.05cm, margin: 0pt)\n#set text(font: "Lato")\n'
        + body
        + "\n"
    )
    ss.PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    for old in ss.PREVIEW_DIR.glob("*.png"):
        old.unlink()
    subprocess.run(["typst", "compile", "_test.typ", "_test.pdf"], cwd=ss.OUT_DIR, check=True)
    subprocess.run(
        ["typst", "compile", "--format", "png", "--ppi", "72", "_test.typ", "preview/p{0p}.png"],
        cwd=ss.OUT_DIR,
        check=True,
    )
    res = []
    for i, p in enumerate(svgs, 1):
        src = next(ss.PREVIEW_DIR.glob(f"p0*{i}.png"), None) if False else None
        for cand in (f"p{i:02d}.png", f"p{i}.png", f"p{i:03d}.png"):
            if (ss.PREVIEW_DIR / cand).exists():
                src = ss.PREVIEW_DIR / cand
                break
        dst = ss.PREVIEW_DIR / (p.stem + ".png")
        src.rename(dst)
        res.append(dst)
    return res


def chart_preview() -> list:
    """Chart-only SVGs on a slide-sized page (title/notes areas left empty) -> `_test_chart.typ`, PNG previews."""
    import subprocess

    d = ss.OUT_DIR / "chart"
    svgs = sorted(d.glob("F*_s*.svg")) + sorted(d.glob("F4_poc.svg"))
    pages = "\n".join(
        f'#image("chart/{p.name}", width: 100%, height: 100%, fit: "contain")'
        + ("\n#pagebreak()" if i < len(svgs) - 1 else "")
        for i, p in enumerate(svgs)
    )
    (ss.OUT_DIR / "_test_chart.typ").write_text(
        '#set page(width: 33.867cm, height: 19.05cm, margin: (x: 1.5cm, top: 4cm, bottom: 1cm), fill: rgb("#FBF7F2"))\n'
        '#set text(font: "Lato")\n' + pages + "\n"
    )
    pv = ss.PREVIEW_DIR / "chart"
    pv.mkdir(parents=True, exist_ok=True)
    for old in pv.glob("*.png"):
        old.unlink()
    subprocess.run(
        [
            "typst",
            "compile",
            "--format",
            "png",
            "--ppi",
            "72",
            "_test_chart.typ",
            "preview/chart/p{0p}.png",
        ],
        cwd=ss.OUT_DIR,
        check=True,
    )
    res = []
    for i, p in enumerate(svgs, 1):
        src = next(pv / c for c in (f"p{i:02d}.png", f"p{i}.png") if (pv / c).exists())
        dst = pv / (p.stem + ".png")
        src.rename(dst)
        res.append(dst)
    return res
