# ruff: noqa: E501
"""Build docs/preprint/claims.yaml and claims.md from existing result files.

Reads only aggregates already on disk (JSON, CSV, interim caches). Computes nothing new
except trivial arithmetic on cached values (marked in `zrodlo`). Run:

    uv run --frozen python scripts/extract_claims.py
"""

from __future__ import annotations

import csv
import glob
import json
import math
import pickle
import re
from collections import Counter
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "preprint"

MINUS = "\\textminus{}"


def jload(p: str):
    return json.loads((ROOT / p).read_text())


def pload(stem: str):
    path = glob.glob(str(ROOT / "data/interim/h2" / f"{stem}-*.pkl"))[0]
    with open(path, "rb") as fh:
        return pickle.load(fh)


def _read_csv(p: str):
    with (ROOT / p).open() as fh:
        return list(csv.DictReader(fh))


def csv_rows(p: str):
    return _read_csv(p)


def grep_nb(path: str, needle: str) -> bool:
    return needle in (ROOT / path).read_text()


def rnd(x: float, dec: int) -> str:
    q = Decimal(1).scaleb(-dec)
    d = Decimal(repr(float(x))).quantize(q, rounding=ROUND_HALF_UP)
    s = format(d, "f")
    if d == 0 and s.startswith("-"):
        s = s[1:]
    return s


def num(x: float, dec: int, tex: bool, sign: bool = False) -> str:
    s = rnd(x, dec)
    neg = s.startswith("-")
    body = s[1:] if neg else s
    body = body.replace(".", ",")
    if neg:
        return (MINUS if tex else "\u2212") + body
    return ("+" + body) if sign else body


def integer(x: int, tex: bool) -> str:
    s = f"{int(x):,}".replace(",", "\\,") if tex else f"{int(x):,}".replace(",", " ")
    return s


CLAIMS: list[dict] = []
BIB_SOURCES: dict[str, str] = {}

FORB_COMMON = [
    "preferują",
    "wolą",
    "premia",
    "powoduje",
    "wygrywa",
    "dowodzi",
    "decyzja o najmie",
]


def add(
    id,
    strumien,
    tresc,
    *,
    value=None,
    lo=None,
    hi=None,
    dec=2,
    kind="num",
    sign=False,
    ci_level=95,
    estymator="",
    skala="",
    N=None,
    ver="v1",
    status="eksploracyjne",
    src="",
    weryf="json",
    fig="",
    forb=None,
    caveat="",
    human="nie",
    extra_ci_note="",
    tex_override=None,
    plain_override=None,
):
    def _py(x):
        return (
            x if x is None else (int(x) if kind == "int" and not isinstance(x, bool) else float(x))
        )

    value, lo, hi = _py(value), _py(lo), _py(hi)
    N = None if N is None else int(N)
    d = {
        "id": id,
        "strumien": strumien,
        "tresc_dozwolona": tresc,
        "wartosc": value,
        "ci": None
        if lo is None
        else {"poziom": ci_level, "lo": lo, "hi": hi, "uwaga": extra_ci_note},
        "estymator": estymator,
        "skala": skala,
        "proba_N": N,
        "wersja_danych": ver,
        "status": status,
        "zrodlo": src,
        "weryfikacja": weryf,
        "figura_lub_tabela": fig,
        "zakazane_sformulowania": forb or [],
        "zastrzezenie": caveat,
        "do_weryfikacji_przez_czlowieka": human,
        "_kind": kind,
        "_dec": dec,
        "_sign": sign,
    }
    for tex in (True, False):
        key = "makro_tekst" if tex else "makro_plain"
        if value is None:
            d[key] = ""
            d[key + "_v"] = ""
            d[key + "_ci"] = ""
            continue
        pct = "\\%" if tex else "%"
        pp = " p.p."
        if kind == "int":
            v = integer(value, tex)
            ci = ""
        else:
            v = num(value, dec, tex, sign)
            if kind == "pct":
                v += pct
            elif kind == "pp":
                v += pp
            ci = ""
            if lo is not None:
                ci = f"{num(lo, dec, tex, sign)}; {num(hi, dec, tex, sign)}"
        full = v if not ci else f"{v} ({ci_level}{pct} CI: {ci})"
        if not tex and ci:
            full = full
        d[key] = full
        d[key + "_v"] = v
        d[key + "_ci"] = ci
    if tex_override:
        d["makro_tekst"] = tex_override
        d["makro_tekst_v"] = tex_override
    if plain_override:
        d["makro_plain"] = plain_override
        d["makro_plain_v"] = plain_override
    CLAIMS.append(d)
    return d


# ----------------------------------------------------------------------------- sources
G = jload("reports/graph/numbers.json")
R3 = jload("reports/h3a/results.json")
A3 = jload("reports/h3a/audit_results.json")
V1D = jload("reports/h1/v1_diff_vs_v0.json")
F1 = jload("reports/figures/data/F1.json")
F2 = jload("reports/figures/data/F2.json")
F3 = jload("reports/figures/data/F3.json")
F5 = jload("reports/figures/data/F5.json")
F6 = jload("reports/figures/data/F6.json")
TA = jload("reports/tag-validation/A/summary.json")
TB = jload("reports/tag-validation/B/summary.json")
REP = {
    (r["section"], r["quantity"]): r
    for r in csv_rows("reports/h1/rebase/v0_v1_reported_numbers.csv")
}
BLK = {(r["quantity"], r["definition"]): r for r in csv_rows("reports/h1/rebase/blocks_vi.csv")}
DSENS = {r["scenario"]: r for r in csv_rows("reports/h1/rebase/dictionary_sensitivity.csv")}
S12 = csv_rows("reports/h1/rebase/sensitivity12_v1.csv")
Z2M = pload("z2_matrix")
Z2B = pload("z2_bridge")

NB_H1 = "notebooks/h1-hypothesis-rendered.md"
NB_H2 = "notebooks/h2_demographics.md"
NB_H3 = "notebooks/H3a-rendered.md"
NB_GA = "notebooks/graph_a_structure-rendered.md"
NB_GB = "notebooks/graph_b_reciprocity-rendered.md"
GNUM = "reports/graph/numbers.json"
H3R = "reports/h3a/results.json"
H3A = "reports/h3a/audit_results.json"
H1BL = "reports/h1/rebase/blocks_vi.csv"
H1REP = "reports/h1/rebase/v0_v1_reported_numbers.csv"

# ============================================================================= DANE (T1)
assert grep_nb(NB_H1, "116414")
add(
    "d-swipes-all",
    "dane",
    "W bazie zapisano 116 414 swipe'ów (profile i ogłoszenia).",
    value=116414,
    kind="int",
    N=116414,
    ver="v0=v1",
    status="eksploracyjne",
    src=f"{NB_H1} (lejek, §2; wartość 116414); {NB_H2}",
    weryf="notebook",
    fig="T1",
)
fl = R3["flow"]
add(
    "d-swipes-profile",
    "dane",
    "Swipe'y na profile (bez ogłoszeń): 95 144.",
    value=fl[0]["swipes"],
    kind="int",
    N=fl[0]["swipes"],
    ver="v0=v1",
    src=f"{H3R} :: flow[0].swipes",
    weryf="json",
    fig="T1",
)
add(
    "d-swipes-nohyd",
    "dane",
    "Po wykluczeniu kont z Hyderabadu: 94 295.",
    value=fl[1]["swipes"],
    kind="int",
    N=fl[1]["swipes"],
    ver="v0=v1",
    src=f"{H3R} :: flow[1].swipes",
    weryf="json",
    fig="T1",
)
add(
    "d-swipes-age",
    "dane",
    "Ze znanym wiekiem obu stron (próba H2 i H3a): 93 717.",
    value=fl[2]["swipes"],
    kind="int",
    N=fl[2]["swipes"],
    src=f"{H3R} :: flow[2].swipes; {H3A} :: n_main",
    weryf="json",
    fig="T1",
)
add(
    "d-swipes-h1",
    "dane",
    "Z co najmniej jednym wspólnie znanym polem stylu życia (próba H1): 92 754.",
    value=V1D["n_rows"]["h1_sample"],
    kind="int",
    N=V1D["n_rows"]["h1_sample"],
    src=f"reports/h1/v1_diff_vs_v0.json :: n_rows.h1_sample; {GNUM} :: funnel.after_complete_case",
    weryf="json",
    fig="T1",
    caveat="Ta sama liczba w v0 i v1 (v1 zmienia tylko kolumny pochodne od tagów).",
)
add(
    "d-hyd-accounts",
    "dane",
    "Wykluczono 45 kont z Hyderabadu.",
    value=R3["hyderabad"]["accounts"],
    kind="int",
    src=f"{H3R} :: hyderabad.accounts",
    weryf="json",
    fig="T1",
)
add(
    "d-hyd-swipes",
    "dane",
    "Wykluczenie usuwa 849 swipe'ów na profile.",
    value=R3["hyderabad"]["profile_swipes_removed"],
    kind="int",
    src=f"{H3R} :: hyderabad.profile_swipes_removed",
    weryf="json",
    fig="T1",
)
add(
    "d-h1-senders",
    "dane",
    "W próbie H1: 1 525 nadawców.",
    value=G["funnel"]["n_senders"],
    kind="int",
    N=92754,
    src=f"{GNUM} :: funnel.n_senders",
    weryf="json",
    fig="T1",
)
add(
    "d-h1-receivers",
    "dane",
    "W próbie H1: 1 354 odbiorców.",
    value=G["funnel"]["n_receivers"],
    kind="int",
    N=92754,
    src=f"{GNUM} :: funnel.n_receivers",
    weryf="json",
    fig="T1",
)
add(
    "d-age-senders",
    "dane",
    "W próbie ze znanym wiekiem: 1 538 nadawców.",
    value=fl[2]["nadawcy"],
    kind="int",
    N=93717,
    src=f"{H3R} :: flow[2].nadawcy",
    weryf="json",
    fig="T1",
)
add(
    "d-age-receivers",
    "dane",
    "W próbie ze znanym wiekiem: 1 359 odbiorców.",
    value=fl[2]["odbiorcy"],
    kind="int",
    N=93717,
    src=f"{H3R} :: flow[2].odbiorcy",
    weryf="json",
    fig="T1",
)
add(
    "d-right-share-h1",
    "dane",
    "W próbie H1 prawych swipe'ów jest 20,7%.",
    value=float(REP[("E1", "odsetek prawych")]["estimate_v1"]) * 100,
    dec=1,
    kind="pct",
    N=92754,
    src=f"{H1REP} :: E1 / odsetek prawych",
    weryf="json",
    fig="T1",
)
add(
    "d-right-share-age",
    "dane",
    "W próbie ze znanym wiekiem prawych swipe'ów jest 20,6%.",
    value=F3["panel_a"]["base_rate_pct"],
    dec=1,
    kind="pct",
    N=93717,
    src="reports/figures/data/F3.json :: panel_a.base_rate_pct",
    weryf="json",
    fig="T1",
)
add(
    "d-sex-sample",
    "dane",
    "Macierz par płci opiera się na 91 598 swipe'ach z płcią F lub M po obu stronach.",
    value=F2["n_swipes_FM"],
    kind="int",
    N=F2["n_swipes_FM"],
    src="reports/figures/data/F2.json :: n_swipes_FM",
    weryf="json",
    fig="F2, T1",
)
add(
    "d-sex-O",
    "dane",
    "Płeć O (2 697 swipe'ów po którejkolwiek stronie) jest poza modelami: komórki za małe do wnioskowania.",
    value=F2["n_swipes_O_excluded"],
    kind="int",
    src="reports/figures/data/F2.json :: n_swipes_O_excluded",
    weryf="json",
    fig="F2",
)
add(
    "d-pairs",
    "dane",
    "Par z zapisanymi swipe'ami obu stron jest 7 715.",
    value=G["funnel"]["n_pairs_both"],
    kind="int",
    ver="v0",
    src=f"{GNUM} :: funnel.n_pairs_both",
    weryf="json",
    fig="T1, F6",
    caveat="Karta M1 podaje 7 790 par; patrz DISCREPANCIES D-05. Wersja danych grafu (v0) niezweryfikowana.",
    human="tak: wyjaśnić 7 715 vs 7 790",
)
add(
    "d-matches",
    "dane",
    "Wśród nich zrekonstruowano 482 matche (obustronny prawy swipe).",
    value=G["funnel"]["n_matches_reconstructed"],
    kind="int",
    ver="v0",
    src=f"{GNUM} :: funnel.n_matches_reconstructed",
    weryf="json",
    fig="T1, F6",
    caveat="Karta M1 podaje 487; patrz DISCREPANCIES D-05.",
    human="tak: wyjaśnić 482 vs 487",
)
add(
    "d-v1-interests-changed",
    "dane",
    "Przejście z v0 na v1 zmienia zbiór zainteresowań w 56,6% swipe'ów próby H1.",
    value=V1D["share_changed_h1_sample"]["interests_set"] * 100,
    dec=1,
    kind="pct",
    N=92754,
    src="reports/h1/v1_diff_vs_v0.json :: share_changed_h1_sample.interests_set",
    weryf="json",
    fig="T1",
)
add(
    "d-v1-lifestyle-shared-changed",
    "dane",
    "Zmienia liczbę wspólnych tagów stylu życia w 16,5% swipe'ów.",
    value=V1D["share_changed_h1_sample"]["lifestyle_shared_tags_n"] * 100,
    dec=1,
    kind="pct",
    N=92754,
    src="reports/h1/v1_diff_vs_v0.json :: share_changed_h1_sample.lifestyle_shared_tags_n",
    weryf="json",
)
add(
    "d-v1-field-changed",
    "dane",
    "Nie zmienia statusu zgodności żadnego z 7 pól stylu życia (0,0%).",
    value=V1D["share_changed_h1_sample"]["lifestyle_field"] * 100,
    dec=1,
    kind="pct",
    N=92754,
    src="reports/h1/v1_diff_vs_v0.json :: share_changed_h1_sample.lifestyle_field",
    weryf="json",
)
asof = R3["asof_source_counts"]["s"]
add(
    "d-asof-first-sender",
    "dane",
    "Dla 46,3% swipe'ów na profile cechy nadawcy pochodzą z pierwszej wersji profilu (reguła as-of, D7).",
    value=asof["first_version"] / sum(asof.values()) * 100,
    dec=1,
    kind="pct",
    N=sum(asof.values()),
    src=f"{H3R} :: asof_source_counts.s.first_version / suma (arytmetyka na wartościach z pliku)",
    weryf="json",
    caveat="Czas znany tylko w dniach; kosz first_version pokrywa się z dniem założenia konta.",
    human="nie",
)
add(
    "d-bio-empty",
    "dane",
    "Puste bio ma 45,0% ekspozycji (swipe'ów).",
    value=R3["desc"]["share_empty_swipes"] * 100,
    dec=1,
    kind="pct",
    N=93717,
    src=f"{H3R} :: desc.share_empty_swipes",
    weryf="json",
)
share1820 = Z2M.groupby("receiver_band")["n"].sum()["18-20"] / Z2M["n"].sum() * 100
add(
    "d-share-1820",
    "dane",
    "Na profile z pasma 18–20 przypada 65,6% swipe'ów; próba jest wąska i studencka.",
    value=share1820,
    dec=1,
    kind="pct",
    N=int(Z2M["n"].sum()),
    src="data/interim/h2/z2_matrix-*.pkl :: sum(n | receiver_band=18-20)/sum(n) (arytmetyka na cache)",
    weryf="cache",
    caveat="Notatki podają 65% wyświetlanych *profili* (G13, karta); tu liczymy udział *swipe'ów* z cache. To inna wielkość.",
    human="tak: potwierdzić, czy wolno podać udział swipe'ów zamiast profili (G13)",
)
assert grep_nb(NB_H3, "74-81%")
add(
    "d-lifestyle-missing",
    "dane",
    "Pięć z siedmiu pól stylu życia ma 74–81% braków na poziomie profili (rozdzielczość pomiaru).",
    value=None,
    src=f"{NB_H3} (tekst: „74-81% w 5 z 7 pól”); docs/rentfriends_hipotezy_karta_eksploracji.md G14",
    weryf="notebook",
    fig="Ograniczenia",
    caveat="Liczba występuje w tekście notebooka; tekstowo wpisana w ograniczeniach jako „74–81%”.",
    human="nie: to zdanie z notebooka",
)

# ============================================================================= GRAF (a)
V = F1["values"]
ST = F1["steps"]
GA = "reports/figures/data/F1.json"
common_ga = dict(
    ver="v0",
    N=92754,
    status="eksploracyjne",
    fig="F1",
    estymator="P1 (transduktywny), bez CI",
    skala="logLoss",
    caveat="Wynik wstępny: brak CI, brak P2 dla drabiny, skrócony trening, wersja danych niezweryfikowana.",
)
add(
    "g-naive",
    "graf",
    "logLoss modelu naiwnego (stała równa odsetkowi prawych): 0,5101.",
    value=V["naive"],
    dec=4,
    kind="num",
    src=f"{GA} :: values.naive; {GNUM} :: results_a.baseline_logloss",
    **common_ga,
)
add(
    "g-m0",
    "graf",
    "M0 (cechy pary): logLoss 0,4987.",
    value=V["M0"],
    dec=4,
    src=f"{GA} :: values.M0",
    **common_ga,
)
add(
    "g-m1",
    "graf",
    "M1 (M0 + propensje nadawcy i odbiorcy): logLoss 0,3160.",
    value=V["M1"],
    dec=4,
    src=f"{GA} :: values.M1",
    **common_ga,
)
add(
    "g-m2",
    "graf",
    "M2 (M1 + interakcja nadawca×odbiorca): logLoss 0,2801.",
    value=V["M2"],
    dec=4,
    src=f"{GA} :: values.M2",
    **common_ga,
)
add(
    "g-m3",
    "graf",
    "M3 (LightGCN): logLoss 0,2765.",
    value=V["M3"],
    dec=4,
    src=f"{GA} :: values.M3",
    **common_ga,
)
add(
    "g-step-naive-m0",
    "graf",
    "Krok naiwny → M0: −0,0114.",
    value=V["M0"] - V["naive"],
    dec=4,
    sign=True,
    src=f"{GA} :: values.M0 − values.naive (arytmetyka)",
    **common_ga,
)
add(
    "g-step-m0-m1",
    "graf",
    "Krok M0 → M1 (propensje węzłów): −0,1827.",
    value=ST["M0->M1"],
    dec=4,
    sign=True,
    src=f"{GA} :: steps.M0->M1",
    **common_ga,
)
add(
    "g-step-m1-m2",
    "graf",
    "Krok M1 → M2 (interakcja nadawca×odbiorca): −0,0359.",
    value=ST["M1->M2"],
    dec=4,
    sign=True,
    src=f"{GA} :: steps.M1->M2",
    **common_ga,
)
add(
    "g-step-m2-m3",
    "graf",
    "Krok M2 → M3 (LightGCN): −0,0036.",
    value=ST["M2->M3"],
    dec=4,
    sign=True,
    src=f"{GA} :: steps.M2->M3",
    **common_ga,
)
add(
    "g-step-m1-m3",
    "graf",
    "M3 − M1: −0,0395 (estymata punktowa, bez CI).",
    value=V["M3"] - V["M1"],
    dec=4,
    sign=True,
    src=f"{GA} :: values.M3 − values.M1 (arytmetyka)",
    **common_ga,
)
add(
    "g-auc-m1-p1",
    "graf",
    "AUC M1 w protokole P1 wynosi 0,903; nie oznacza to trafności dla nowego użytkownika.",
    value=G["M1_P1"]["auc"],
    dec=3,
    ver="v0",
    N=92754,
    estymator="P1",
    skala="AUC",
    status="eksploracyjne",
    src=f"{GNUM} :: M1_P1.auc",
    fig="F1",
    weryf="json",
    caveat="P1 zna propensję nadawcy z innych jego swipe'ów.",
    forb=["AUC 0,90 jako wynik nagłówkowy"],
)
add(
    "g-auc-m1-p2",
    "graf",
    "W protokole zimnego startu (P2, tylko M1) AUC wynosi 0,624.",
    value=G["M1_P2"]["auc"],
    dec=3,
    ver="v0",
    N=92754,
    estymator="P2 (GroupKFold po nadawcy), tylko M1",
    skala="AUC",
    status="eksploracyjne",
    src=f"{GNUM} :: M1_P2.auc",
    fig="Ograniczenia",
    weryf="json",
    caveat="P2 jest w pliku tylko dla M1; drabina nie ma P2, brak CI.",
    human="tak: potwierdzić, że M1_P2 oznacza zimny start po nadawcy (definicja protokołu nie jest w pliku)",
)
add(
    "g-m4-withdrawn",
    "graf",
    "M4 (GraphSAGE) wycofano: wyniki są identyczne z M1 co do czwartego miejsca po przecinku, więc to błąd lub fallback, nie wynik.",
    value=None,
    ver="v0",
    src=f"{GNUM} :: results_a.logloss_p1[M1]=0.31601, [M4]=0.31600; reports/figures/data/F1.json :: excluded",
    weryf="json",
    fig="F1, Ograniczenia",
    caveat="Nie opisujemy GNN z cechami.",
    human="nie",
)

# ============================================================================= GRAF (b)
RB = G["results_b"]
cb = dict(
    ver="v0",
    N=RB["n_pairs"],
    status="eksploracyjne",
    fig="F6",
    estymator="Σ p̂_AB·p̂_BA, p̂ z M1 w cross-fittingu; node bootstrap",
    skala="liczba matchy / stosunek",
    caveat="CI nie obejmuje niepewności p̂; kalibracja p̂ w uniwersum par nie została sprawdzona.",
)
add(
    "g-obs-matches",
    "graf",
    "Obserwowane matche w parach z decyzją obu stron: 482.",
    value=RB["observed_matches"],
    kind="int",
    src=f"{GNUM} :: results_b.observed_matches; reports/figures/data/F6.json",
    **cb,
)
add(
    "g-exp-matches",
    "graf",
    "Oczekiwane przy niezależności decyzji, warunkowo na propensjach i cechach pary: 341,8.",
    value=RB["expected_matches"],
    dec=1,
    src=f"{GNUM} :: results_b.expected_matches",
    **cb,
)
add(
    "g-ratio",
    "graf",
    "Stosunek obserwowanych do oczekiwanych matchy: 1,41 (95% CI 1,27–1,54, node bootstrap).",
    value=RB["ratio_obs_exp"],
    lo=RB["bootstrap_ci_lo"],
    hi=RB["bootstrap_ci_hi"],
    dec=2,
    src=f"{GNUM} :: results_b.ratio_obs_exp, bootstrap_ci_lo/hi",
    forb=["wzajemność", "dopasowanie", "wspólny gust jako wniosek"],
    **cb,
)
add(
    "g-obs-share",
    "graf",
    "Obserwowane matche to 6,2% par.",
    value=F6["observed_share_pct"],
    dec=1,
    kind="pct",
    src="reports/figures/data/F6.json :: observed_share_pct",
    **cb,
)
add(
    "g-exp-share",
    "graf",
    "Oczekiwane to 4,4% par.",
    value=F6["expected_share_pct"],
    dec=1,
    kind="pct",
    src="reports/figures/data/F6.json :: expected_share_pct",
    **cb,
)
add(
    "g-calib-threshold",
    "graf",
    "Nadwyżka znika, gdyby p̂ było zaniżone o ok. 18,7% w każdym kierunku.",
    value=(math.sqrt(RB["ratio_obs_exp"]) - 1) * 100,
    dec=1,
    kind="pct",
    src=f"√({GNUM} :: results_b.ratio_obs_exp) − 1 (arytmetyka); zob. captions.md F6",
    **cb,
    human="nie",
)
assert grep_nb(NB_GB, "246")
add(
    "g-single-swipe",
    "graf",
    "246 matchy z zapisanym jednym swipe'em jest poza próbą (G15); wrażliwość na nie nie została policzona.",
    value=246,
    kind="int",
    ver="v0",
    N=RB["n_pairs"],
    status="eksploracyjne",
    src=f"{NB_GB} (tekst: „246 matchy z jednym swipe'em (wykluczone)”)",
    weryf="notebook",
    fig="Ograniczenia",
)
add(
    "g-b-explanations",
    "graf",
    "Nadwyżka jest zgodna z czterema nierozróżnionymi wyjaśnieniami: wspólny gust, mechanizm feedu (G1), błędna kalibracja p̂, selekcja par.",
    value=None,
    ver="v0",
    status="eksploracyjne",
    src="docs/aggregation/notatka_strumien_grafowy.md §4.3; reports/figures/captions.md F6",
    weryf="tylko-notatka",
    fig="F6",
    caveat="Brzmienie z notatki; nie ma liczby.",
    human="nie: brak liczby, ale potwierdzić brzmienie",
)

# ============================================================================= GRAF (c)
add(
    "g-c-withdrawn",
    "graf",
    "Analiza lig pożądania została wycofana z powodu błędu w mapowaniu indeksów i wymaga powtórzenia.",
    value=None,
    ver="v0",
    status="eksploracyjne",
    src="reports/figures/GAPS.md pozycja #2 (F4)",
    weryf="tylko-notatka",
    fig="Wyniki (jedno zdanie)",
    forb=["silna hierarchia akceptacji", "replikacja Brucha i Newmana", "wnioski z krzywej"],
    caveat="Zero liczb i wniosków z krzywej.",
    human="tak: potwierdzić, że błąd mapowania został stwierdzony (GAPS #2)",
)

# ============================================================================= H2
common_h2 = dict(
    estymator="stawki surowe ważone swipe'ami, bootstrap po nadawcach",
    skala="% prawych swipe'ów",
    ver="v1",
    status="eksploracyjne",
    weryf="json",
)
for k, lab in [("F->F", "F→F"), ("F->M", "F→M"), ("M->F", "M→F"), ("M->M", "M→M")]:
    c = F2["cells"][k]
    add(
        f"h2-rate-{k.replace('->', '')}",
        "H2",
        f"Stawka prawych swipe'ów {lab}: {rnd(c['rate_pct'], 1).replace('.', ',')}%.",
        value=c["rate_pct"],
        lo=c["ci_lo_pct"],
        hi=c["ci_hi_pct"],
        dec=1,
        kind="pct",
        N=c["n_swipes"],
        src=f"reports/figures/data/F2.json :: cells[{k}]",
        fig="F2",
        **common_h2,
        caveat="Nieskorygowane; zachowanie wśród profili pokazanych przez feed (G1).",
        forb=["wolą"] + FORB_COMMON,
    )
add(
    "h2-gap-F",
    "H2",
    "Luka odbiorca F − odbiorca M u nadawców F: 11,5 p.p. (różnica punktowa, bez CI).",
    value=F2["gaps_pp"]["F"],
    dec=1,
    kind="pp",
    N=F2["n_swipes_FM"],
    src="reports/figures/data/F2.json :: gaps_pp.F",
    fig="F2",
    **common_h2,
    caveat="Różnica punktowa; CI różnicy luk nie policzono (GAPS #7).",
)
add(
    "h2-gap-M",
    "H2",
    "Luka odbiorca F − odbiorca M u nadawców M: 9,7 p.p. (różnica punktowa, bez CI).",
    value=F2["gaps_pp"]["M"],
    dec=1,
    kind="pp",
    N=F2["n_swipes_FM"],
    src="reports/figures/data/F2.json :: gaps_pp.M",
    fig="F2",
    **common_h2,
    caveat="Różnica punktowa; CI różnicy luk nie policzono (GAPS #7).",
)
add(
    "h2-gap-diff",
    "H2",
    "Luki różnią się o 1,9 p.p.: na skali punktów procentowych niemal równoległe.",
    value=F2["gaps_pp"]["F"] - F2["gaps_pp"]["M"],
    dec=1,
    kind="pp",
    N=F2["n_swipes_FM"],
    src="F2.json :: gaps_pp.F − gaps_pp.M (arytmetyka na wartościach z pliku)",
    fig="F2",
    **common_h2,
    caveat="Różnica luk bez CI; nie opisujemy jej jako efektu własnej płci nadawcy.",
    forb=["premia za własną płeć"],
    human="tak: notatka H2 oznacza rachunek różnicy luk jako [własne]; tu liczone z F2.json, ale CI brak",
)
pa = {r["diff_bands"]: r for r in F3["panel_a"]["rows"]}
common_age = dict(
    estymator="stawki surowe, nadawcy 18–20, bootstrap po nadawcach",
    skala="% prawych swipe'ów",
    ver="v1",
    status="post hoc",
    weryf="json",
    fig="F3a",
)
for dbd, lab in [
    (0, "to samo pasmo (18–20)"),
    (1, "odbiorca starszy o 1 pasmo"),
    (2, "starszy o 2 pasma"),
    (3, "starszy o 3 pasma"),
]:
    r = pa[dbd]
    add(
        f"h2-age-rate-{dbd}",
        "H2",
        f"Nadawcy 18–20, {lab}: {rnd(r['rate_pct'], 1).replace('.', ',')}% prawych.",
        value=r["rate_pct"],
        lo=r["ci_lo_pct"],
        hi=r["ci_hi_pct"],
        dec=1,
        kind="pct",
        N=r["n_swipes"],
        src=f"reports/figures/data/F3.json :: panel_a.rows[diff_bands={dbd}]",
        **common_age,
        caveat="Brak młodszych odbiorców (sufit pasma 18–20); G1.",
        forb=["ludzie wolą podobny wiek"],
    )
pb = {r["term"]: r for r in F3["panel_b"]["rows"]}
common_or = dict(
    estymator="pooled logit, SE klastrowane dwustronnie (nadawca, odbiorca); kontrole: para płci, miasto",
    skala="OR",
    ver="v1",
    status="post hoc",
    weryf="json",
    fig="F3b",
    N=F3["panel_b"]["n"],
    caveat="Nie jest to niezależna replikacja H1 (te same dane, inne kontrole); G1; pasma grube.",
)
for t, lab in [
    ("older_by_1", "starszy o 1 pasmo"),
    ("older_by_2plus", "starszy o 2+ pasma"),
    ("younger_by_1", "młodszy o 1 pasmo"),
]:
    r = pb[t]
    add(
        f"h2-or-{t.replace('_', '-')}",
        "H2",
        f"OR prawego swipe'a, odbiorca {lab} (z kontrolami): {rnd(r['or'], 2).replace('.', ',')}.",
        value=r["or"],
        lo=r["lo"],
        hi=r["hi"],
        dec=2,
        src=f"reports/figures/data/F3.json :: panel_b.rows[{t}]",
        **common_or,
        forb=["kara za starszego jako preferencja", "ludzie wolą podobny wiek"],
        human="tak: interpretacja kierunku (kara za starszego odbiorcę) pochodzi z notatek",
    )
b1 = Z2B[(Z2B.step.str.startswith("1.")) & (Z2B.term == "older_by_1")].iloc[0]
b2 = Z2B[(Z2B.step.str.startswith("2.")) & (Z2B.term == "older_by_1")].iloc[0]
add(
    "h2-or-bridge-older1-h1sample",
    "H2",
    "Bez kontroli, w próbie H1 (92 754): OR dla starszego o 1 pasmo to 0,62.",
    value=b1["or"],
    lo=b1["or_lo"],
    hi=b1["or_hi"],
    dec=2,
    N=int(b1["n"]),
    estymator="logit, SE po nadawcy, bez kontroli",
    skala="OR",
    ver="v1",
    status="post hoc",
    src="data/interim/h2/z2_bridge-*.pkl :: step 1., older_by_1",
    weryf="cache",
    fig="F3 (tylko tekst)",
    caveat="Most H1→H2: różnicę względem 0,67 tłumaczą kontrole, nie próba ani klastrowanie.",
)
for step, nm, lab in [
    ("1.", "h1sample", "próba H1 (92 754)"),
    ("2.", "h2sample", "próba H2 (93 717)"),
]:
    r = Z2B[(Z2B.step.str.startswith(step)) & (Z2B.term == "older_by_2plus")].iloc[0]
    add(
        f"h2-or-bridge-older2-{nm}",
        "H2",
        f"Most H1→H2, starszy o 2+, {lab}: {rnd(r['or'], 3).replace('.', ',')}.",
        value=r["or"],
        lo=r["or_lo"],
        hi=r["or_hi"],
        dec=3,
        N=int(r["n"]),
        estymator="logit, SE po nadawcy, bez kontroli",
        skala="OR",
        ver="v1",
        status="post hoc",
        src=f"data/interim/h2/z2_bridge-*.pkl :: step {step}, older_by_2plus",
        weryf="cache",
        fig="DISCREPANCIES D-01",
        caveat="Rejestr rozbieżności 0,36 vs 0,35; nie używane w tekście głównym.",
    )
assert grep_nb(NB_H2, "Warunkowy (GLMM)")
add(
    "h2-glmm-scale",
    "H2",
    "Model z losowymi wyrazami wolnymi nadawcy i odbiorcy (GLMM) daje OR warunkowe, dalej od 1 niż pooled; to inna wielkość, nie konkurencyjna replikacja.",
    value=None,
    ver="v1",
    status="post hoc",
    estymator="GLMM (lme4) vs pooled",
    skala="OR",
    src=f"{NB_H2} (tekst „Warunkowy (GLMM)”, sekcja o estymatorach)",
    weryf="notebook",
    fig="Metody",
    caveat="Wąskie CI GLMM dla efektów zależnych od nadawcy nie trafiają do wniosków.",
    human="tak: uzasadnienie wyboru pooled po zobaczeniu wyników (D18 vs pooled)",
)
add(
    "h2-var-sender",
    "H2",
    "Wariancja efektu losowego nadawcy na skali logitowej: 7,43 (lme4, H3a).",
    value=A3["z2_lme4_diag"]["var_sender"],
    dec=2,
    estymator="GLMM, lme4",
    skala="wariancja (logit)",
    ver="v1",
    N=93717,
    status="pre-rejestrowane",
    src=f"{H3A} :: z2_lme4_diag.var_sender",
    weryf="json",
    fig="Wyniki (propensje)",
)
add(
    "h2-var-receiver",
    "H2",
    "Wariancja efektu losowego odbiorcy: 0,56.",
    value=A3["z2_lme4_diag"]["var_receiver"],
    dec=2,
    estymator="GLMM, lme4",
    skala="wariancja (logit)",
    ver="v1",
    N=93717,
    status="pre-rejestrowane",
    src=f"{H3A} :: z2_lme4_diag.var_receiver",
    weryf="json",
    fig="Wyniki (propensje)",
)


# ============================================================================= H1
def blk(q, d):
    return BLK[(q, d)]


def addcsv(id, tresc, row, vcol="estimate", lo="ci_low", hi="ci_high", scale=1.0, **kw):
    return add(
        id,
        "H1",
        tresc,
        value=float(row[vcol]) * scale,
        lo=float(row[lo]) * scale,
        hi=float(row[hi]) * scale,
        **kw,
    )


common_h1 = dict(
    estymator="pooled logit, ΔLL bloków; CI: bootstrap klastrowy (B=1000), szerszy z dwóch (nadawcy/odbiorcy)",
    ver="v1",
    N=92754,
    weryf="json",
)
r = blk("diff: lifestyle - age+interests", "last")
addcsv(
    "h1-crit-diff",
    "Kryterium główne H1: przyrost ΔLL stylu życia minus przyrost wieku z zainteresowaniami: −524,10 (CI: −905,62; −323,40). Kryterium spełnione w kierunku przeciwnym; H1 niepotwierdzona.",
    r,
    dec=2,
    sign=False,
    skala="ΔLL (naiwne)",
    status="konfirmacyjne",
    src=f"{H1BL} :: quantity='diff: lifestyle - age+interests', definition='last'",
    fig="T3",
    forb=["H1 obalona", "styl życia nie ma znaczenia"],
    caveat="ΔLL jest miarą dopasowania (zakłada niezależne swipe'y); nierówna rozdzielczość pomiaru; G1.",
    human="nie",
    **common_h1,
)
r = blk("diff: lifestyle - interests", "last")
addcsv(
    "h1-diff-interests",
    "Styl życia minus zainteresowania: 7,34 (CI: −81,40; 83,00); nierozstrzygnięte.",
    r,
    dec=2,
    skala="ΔLL (naiwne)",
    status="konfirmacyjne",
    src=f"{H1BL} :: quantity='diff: lifestyle - interests', definition='last'",
    fig="T3",
    forb=[
        "zainteresowania są najsłabsze",
        "AUC jako blok pierwszy świadczy o przewadze stylu życia",
    ],
    caveat="Zależy od klasyfikacji tagów (jeden recenzent).",
    human="nie",
    **common_h1,
)
r = blk("share: age", "mean")
addcsv(
    "h1-share-age",
    "Wiek odpowiada za 90,6% sumy przyrostów ΔLL.",
    r,
    dec=1,
    kind="pct",
    scale=100,
    skala="udział w sumie ΔLL (średnia po kolejnościach)",
    status="post hoc",
    src=f"{H1BL} :: quantity='share: age', definition='mean'",
    fig="T3",
    caveat="Percentylowe CI nieujemnych przyrostów jest obciążone (Q15).",
    human="nie",
    **common_h1,
)
share_ls = 1 - float(blk("share: age", "mean")["estimate"])
lo_ls = 1 - float(blk("share: age", "mean")["ci_high"])
hi_ls = 1 - float(blk("share: age", "mean")["ci_low"])
add(
    "h1-share-ls-int",
    "H1",
    "Styl życia i zainteresowania razem: 9,4% sumy przyrostów.",
    value=share_ls * 100,
    lo=lo_ls * 100,
    hi=hi_ls * 100,
    dec=1,
    kind="pct",
    estymator="udział = 1 − udział wieku (udziały sumują się do 1)",
    skala="udział w sumie ΔLL",
    ver="v1",
    N=92754,
    status="post hoc",
    src=f"{H1BL} :: 1 − share: age (arytmetyka na wartościach z pliku)",
    weryf="json",
    fig="T3",
    caveat="Wartość pochodna: przedział odwrócony z przedziału udziału wieku.",
)
for q, lab, idn in [
    ("share: interests", "zainteresowania", "int"),
    ("share: lifestyle", "styl życia", "ls"),
]:
    r = blk(q, "mean")
    addcsv(
        f"h1-share-{idn}",
        f"Udział bloku: {lab}.",
        r,
        dec=1,
        kind="pct",
        scale=100,
        skala="udział w sumie ΔLL",
        status="post hoc",
        src=f"{H1BL} :: quantity='{q}', definition='mean'",
        fig="T3",
        human="nie",
        **common_h1,
    )
r = blk("ratio: lifestyle / interests", "mean")
addcsv(
    "h1-ratio-v1",
    "Stosunek ΔLL stylu życia do zainteresowań (v1): 1,41 (CI: 0,18; 13,18), przedział obejmuje 1.",
    r,
    dec=2,
    skala="stosunek ΔLL",
    status="post hoc",
    src=f"{H1BL} :: quantity='ratio: lifestyle / interests', definition='mean'",
    fig="T3",
    caveat="Zależy od słownika tagów; przedział obejmuje 1 w każdym z 5 wariantów.",
    forb=["zainteresowania są najsłabsze"],
    human="nie",
    **common_h1,
)
r0 = DSENS["i"]
add(
    "h1-ratio-v0",
    "H1",
    "Przed decyzjami walidacji tagów (v0) stosunek wynosił 3,05 (CI: 0,27; 26,03).",
    value=float(r0["ratio: lifestyle / interests [mean]"]),
    lo=float(r0["ratio: lifestyle / interests [mean] lo"]),
    hi=float(r0["ratio: lifestyle / interests [mean] hi"]),
    dec=2,
    ver="v0",
    N=92754,
    estymator=common_h1["estymator"],
    skala="stosunek ΔLL",
    status="post hoc",
    src="reports/h1/rebase/dictionary_sensitivity.csv :: scenario=i, ratio: lifestyle / interests [mean]",
    weryf="json",
    fig="T3",
    caveat="Wyniki zmienia klasyfikacja tagów, nie dane źródłowe.",
)
for d_, idn, lab in [("last", "last", "ostatni"), ("first", "first", "pierwszy")]:
    q = f"CV auc [{d_}]: gain: lifestyle"
    row = REP[("E4/E5", q)]
    add(
        f"h1-auc-gain-{idn}",
        "H1",
        f"Przyrost AUC poza próbą dla stylu życia jako blok {lab}: "
        + ("+0,0007" if d_ == "last" else "+0,0099")
        + ".",
        value=float(row["estimate_v1"]),
        lo=float(row["ci_low_v1"]),
        hi=float(row["ci_high_v1"]),
        dec=4,
        sign=True,
        estymator="walidacja krzyżowa 5 foldów po nadawcach, sparowany bootstrap",
        skala="ΔAUC",
        ver="v1",
        N=92754,
        status="konfirmacyjne",
        src=f"{H1REP} :: E4/E5 / '{q}'",
        weryf="json",
        fig="T3",
        caveat="Jeden podział CV; CI warunkowe na modelach foldów. Zależność od definicji bloku (pierwszy vs ostatni).",
        human="nie",
    )
for key, idn, lab in [("controls", "controls", "same kontrole"), ("full", "full", "model pełny")]:
    row = REP[("CV poziomy", f"AUC (średnia z 5 foldów): {key}")]
    add(
        f"h1-auc-{idn}",
        "H1",
        f"AUC poza próbą, {lab}: " + ("0,616" if key == "controls" else "0,643") + ".",
        value=float(row["estimate_v1"]),
        dec=3,
        estymator="CV 5 foldów po nadawcach, średnia z foldów",
        skala="AUC",
        ver="v1",
        N=92754,
        status="eksploracyjne",
        src=f"{H1REP} :: CV poziomy / AUC (średnia z 5 foldów): {key}",
        weryf="json",
        fig="T3",
        caveat="Bez CI (średnia z foldów). Moc predykcyjna wszystkich bloków jest mała.",
    )
for q, nm in [("age", "wiek"), ("lifestyle", "styl życia"), ("interests", "zainteresowania")]:
    r = blk(f"dll: {q}", "mean")
    add(
        f"h1-dll-{q}",
        "H1",
        f"Średni przyrost ΔLL bloku {nm}.",
        value=float(r["estimate"]),
        lo=float(r["ci_low"]),
        hi=float(r["ci_high"]),
        dec=2,
        skala="ΔLL (średnia po kolejnościach)",
        status="post hoc",
        src=f"{H1BL} :: quantity='dll: {q}', definition='mean'",
        fig="T3",
        **common_h1,
        caveat="CI percentylowe, obciążone (Q15).",
    )
add(
    "h1-sens12",
    "H1",
    "W 12 z 12 scenariuszy wrażliwości różnica przyrostów jest ujemna i jej CI nie obejmuje zera.",
    value=sum(1 for r in S12 if r["S-WZ_excludes0"] == "True" and float(r["S-WZ"]) < 0),
    kind="int",
    ver="v1",
    N=92754,
    estymator=common_h1["estymator"],
    skala="liczba scenariuszy",
    status="pre-rejestrowane (8) i post hoc (4)",
    src="reports/h1/rebase/sensitivity12_v1.csv :: kolumny S-WZ, S-WZ_excludes0 (zliczenie)",
    weryf="json",
    fig="T3",
    caveat="Brak scenariusza z Hyderabadem (O12); 8 scenariuszy pre-rejestrowanych, 4 post hoc.",
)
shuf = REP[("tasowanie", "ΔLL stylu życia (tasowanie odbiorców, średnia i 95% pasmo)")]
obs = REP[("tasowanie", "ΔLL stylu życia (obserwowane)")]
add(
    "h1-shuffle-obs",
    "H1",
    "Obserwowany ΔLL stylu życia przewyższa ΔLL po tasowaniu odbiorców (zob. h1-shuffle-null).",
    value=float(obs["estimate_v1"]),
    dec=2,
    estymator="tasowanie całych odbiorców, 500 permutacji",
    skala="ΔLL",
    ver="v1",
    N=92754,
    status="konfirmacyjne",
    src=f"{H1REP} :: tasowanie / ΔLL stylu życia (obserwowane)",
    weryf="json",
    fig="T3",
    caveat="p = 1/501 to dolna granica rozdzielczości testu; brak klastrowania po nadawcach.",
)
add(
    "h1-shuffle-null",
    "H1",
    "Pasmo 95% rozkładu zerowego ΔLL stylu życia.",
    value=float(shuf["estimate_v1"]),
    lo=float(shuf["ci_low_v1"]),
    hi=float(shuf["ci_high_v1"]),
    dec=2,
    estymator="tasowanie całych odbiorców, 500 permutacji",
    skala="ΔLL",
    ver="v1",
    N=92754,
    status="konfirmacyjne",
    src=f"{H1REP} :: tasowanie / ΔLL stylu życia (tasowanie odbiorców…)",
    weryf="json",
    fig="T3",
)
add(
    "h1-dictionary-dependence",
    "H1",
    "Czy styl życia wnosi więcej niż zainteresowania, jest nierozstrzygnięte i zależy od słownika tagów.",
    value=None,
    ver="v1",
    N=92754,
    status="post hoc",
    src=f"{H1BL}; reports/h1/rebase/dictionary_sensitivity.csv",
    weryf="json",
    fig="T3",
    caveat="Jeden recenzent tagów; specyfikacja zmieniana po obejrzeniu wyników.",
    forb=["zainteresowania są najsłabsze"],
    human="tak: decyzje o tagach (cooking, scalenia) podjął jeden recenzent",
)
ager = {k: REP[("E6", f"wiek OR: {k}")] for k in ["older_by_1", "older_by_2plus", "younger_by_1"]}
for k, row in ager.items():
    add(
        f"h1-or-{k.replace('_', '-')}",
        "H1",
        f"H1: OR dla {k}.",
        value=float(row["estimate_v1"]),
        lo=float(row["ci_low_v1"]),
        hi=float(row["ci_high_v1"]),
        dec=2,
        estymator="logit, SE klastrowane po nadawcy (cache H1 age_res)",
        skala="OR",
        ver="v1",
        N=93717,
        status="post hoc",
        src=f"{H1REP} :: E6 / wiek OR: {k}",
        weryf="json",
        fig="DISCREPANCIES D-01",
        caveat="Cache age_res sumuje się do N = 93 717, nie 92 754 (zob. GAPS, DISCREPANCIES D-04). Nie w tekście głównym.",
    )

# ============================================================================= T2 (walidacja instrumentu)
a = TA["agents"]["canonical_tag"]
b = TB["agents"]["proposed_category_claude"]
ct2 = dict(
    estymator="κ Cohena; zgodność z jednym recenzentem (1 runda, reguły zamrożone)",
    ver="v0→v1",
    status="post hoc",
    weryf="json",
    fig="T2",
)
add(
    "t2-a-n",
    "T2",
    "Zadanie A (mapowanie surowych tagów) walidowano na 128 pozycjach.",
    value=TA["n_items"],
    kind="int",
    N=TA["n_items"],
    skala="liczba pozycji",
    src="reports/tag-validation/A/summary.json :: n_items",
    **ct2,
)
add(
    "t2-a-agree",
    "T2",
    "Zgodność w zadaniu A: 96,1%.",
    value=a["agreement"] * 100,
    dec=1,
    kind="pct",
    N=TA["n_items"],
    skala="% zgodności",
    src="reports/tag-validation/A/summary.json :: agents.canonical_tag.agreement",
    **ct2,
)
add(
    "t2-a-kappa",
    "T2",
    "κ w zadaniu A: 0,960 (90% CI 0,928–0,984).",
    value=a["kappa"],
    lo=a["kappa_ci90"][0],
    hi=a["kappa_ci90"][1],
    dec=3,
    ci_level=90,
    N=TA["n_items"],
    skala="κ",
    src="reports/tag-validation/A/summary.json :: agents.canonical_tag.kappa, kappa_ci90",
    caveat="Przedział 90%, nie 95% (notatka H1 nie rozróżnia). κ mierzy zgodność z zamierzeniem codebooka, nie poprawność kategorii.",
    forb=["zwalidowano z kilkoma adnotatorami", "κ potwierdza słownik"],
    human="tak: nie w pełni ślepy jedyny recenzent",
    **ct2,
)
add(
    "t2-a-weighted",
    "T2",
    "Zgodność ważona swipe'ami w zadaniu A: 99,97%.",
    value=a["agreement_weighted"] * 100,
    dec=2,
    kind="pct",
    N=TA["n_items"],
    skala="% zgodności ważonej",
    src="reports/tag-validation/A/summary.json :: agreement_weighted",
    caveat="Dwa miejsca po przecinku, bo 1 miejsce dałoby 100,0%.",
    **ct2,
)
add(
    "t2-b-n",
    "T2",
    "Zadanie B (kategoryzacja tagów) walidowano na 68 pozycjach.",
    value=TB["n_items"],
    kind="int",
    N=TB["n_items"],
    skala="liczba pozycji",
    src="reports/tag-validation/B/summary.json :: n_items",
    **ct2,
)
add(
    "t2-b-agree",
    "T2",
    "Zgodność w zadaniu B: 86,8%.",
    value=b["agreement"] * 100,
    dec=1,
    kind="pct",
    N=TB["n_items"],
    skala="% zgodności",
    src="reports/tag-validation/B/summary.json :: agents.proposed_category_claude.agreement",
    **ct2,
)
add(
    "t2-b-kappa",
    "T2",
    "κ w zadaniu B: 0,756 (90% CI 0,632–0,868).",
    value=b["kappa"],
    lo=b["kappa_ci90"][0],
    hi=b["kappa_ci90"][1],
    dec=3,
    ci_level=90,
    N=TB["n_items"],
    skala="κ",
    src="reports/tag-validation/B/summary.json :: agents.proposed_category_claude.kappa, kappa_ci90",
    caveat="Przedział 90%.",
    human="tak: granica hobby/styl życia słabo zgodna",
    **ct2,
)
add(
    "t2-b-weighted",
    "T2",
    "Zgodność ważona w zadaniu B: 92,3% wobec reguły ≥ 95%: reguła niespełniona.",
    value=b["agreement_weighted"] * 100,
    dec=1,
    kind="pct",
    N=TB["n_items"],
    skala="% zgodności ważonej",
    src="reports/tag-validation/B/summary.json :: agreement_weighted, rule_weighted_agreement_pass=false",
    caveat="Kategorie pochodzą z decyzji końcowych recenzenta, nie z propozycji instrumentu.",
    **ct2,
)
add(
    "t2-threshold",
    "T2",
    "Reguła akceptacji: zgodność ważona ≥ 95%.",
    value=TA["thresholds"]["agree_weighted"] * 100,
    dec=0,
    kind="pct",
    skala="% zgodności ważonej",
    src="reports/tag-validation/A/summary.json :: thresholds.agree_weighted",
    **ct2,
)
add(
    "t2-reviewer",
    "T2",
    "Referencją jest jeden recenzent, nie w pełni ślepy względem propozycji agentów; rzetelność oceny nieoszacowana.",
    value=None,
    src="docs/tag-validation/decisions.md (ostatnia sekcja); reports/tag-validation/*/summary.json :: reference='single reviewer, round 1'",
    caveat="Nie ma testu powtórnego.",
    human="tak: kto był recenzentem i jak ślepa była ocena",
    **ct2,
)

# ============================================================================= H3a
h3 = dict(ver="v1", N=93717, status="pre-rejestrowane", weryf="json", fig="F5")
z1 = A3["z1_trace"]
m1, m2, m3 = z1["M1_lme4"], z1["M2"], z1["M3"]
add(
    "h3a-m1",
    "H3a",
    "M1 (GLMM, lme4): OR 1,13 (95% CI 1,03–1,25) dla niepustego bio odbiorcy.",
    value=m1["or"],
    lo=m1["or_lo95"],
    hi=m1["or_hi95"],
    dec=2,
    estymator="GLMM, skrzyżowane losowe wyrazy wolne nadawcy i odbiorcy (lme4, Wald)",
    skala="OR",
    src=f"{H3A} :: z1_trace.M1_lme4",
    **h3,
    caveat="Etykieta M1 w results.json to „brak oszacowania” (GPBoost bez SE); lme4 w audit_results.json (DISCREPANCIES D-07).",
    forb=["bio powoduje prawe swipe'y"],
    human="tak: lme4 jest warunkowy względem nadawcy i daje 1,13 (jak M2)",
)
add(
    "h3a-m2",
    "H3a",
    "M2 (pooled logit, SE dwustronne): OR 1,13 (95% CI 1,04–1,22).",
    value=m2["or"],
    lo=m2["or_lo95"],
    hi=m2["or_hi95"],
    dec=2,
    estymator="pooled logit, SE klastrowane dwustronnie (CGM)",
    skala="OR",
    src=f"{H3A} :: z1_trace.M2",
    **h3,
    human="nie",
)
add(
    "h3a-m3",
    "H3a",
    "M3 (efekty stałe nadawcy, SE po odbiorcy): OR 1,19 (95% CI 1,07–1,32).",
    value=m3["or"],
    lo=m3["or_lo95"],
    hi=m3["or_hi95"],
    dec=2,
    estymator="logit z FE nadawcy, SE klastrowane po odbiorcy",
    skala="OR",
    src=f"{H3A} :: z1_trace.M3",
    **h3,
    caveat="Podpróba 76 665 obserwacji i 876 nadawców; poza regułą werdyktu.",
    human="tak: różnica M2 vs M3 (1,13 vs 1,19) nie ma przetestowanego wyjaśnienia",
)
ame = R3["verdict"]["ame_M2"]
add(
    "h3a-ame",
    "H3a",
    "Średni efekt krańcowy (M2): 1,9 p.p. (95% CI 0,7–3,1).",
    value=ame["ame_pp"],
    lo=ame["lo95_pp"],
    hi=ame["hi95_pp"],
    dec=1,
    kind="pp",
    estymator="M2, średni efekt krańcowy",
    skala="p.p.",
    src=f"{H3R} :: verdict.ame_M2",
    **h3,
)
add(
    "h3a-margin-lo",
    "H3a",
    "Margines praktycznego zera: OR od 0,905.",
    value=m2["margin_or_lo"],
    dec=3,
    skala="OR",
    src=f"{H3A} :: z1_trace.M2.margin_or_lo",
    ver="v1",
    N=93717,
    status="pre-rejestrowane",
    weryf="json",
    fig="F5",
)
add(
    "h3a-margin-hi",
    "H3a",
    "… do 1,105.",
    value=m2["margin_or_hi"],
    dec=3,
    skala="OR",
    src=f"{H3A} :: z1_trace.M2.margin_or_hi",
    ver="v1",
    N=93717,
    status="pre-rejestrowane",
    weryf="json",
    fig="F5",
)
add(
    "h3a-margin-log",
    "H3a",
    "Margines praktycznego zera na skali log OR: 0,1.",
    value=R3["params"]["margin"],
    dec=1,
    skala="log OR",
    src=f"{H3R} :: params.margin",
    ver="v1",
    N=93717,
    status="pre-rejestrowane",
    weryf="json",
    fig="F5",
)
add(
    "h3a-m2-hi90",
    "H3a",
    "Górna granica 90% CI dla M2 (1,207) przekracza górny margines, więc równoważność zeru nie zachodzi.",
    value=m2["or_hi90"],
    dec=3,
    ci_level=90,
    skala="OR",
    src=f"{H3A} :: z1_trace.M2.or_hi90, equiv=false",
    **{k: v for k, v in h3.items() if k != "N"},
    N=93717,
    caveat="„Potwierdzony” = różny od zera (dolna granica 95% CI > 1), a nie „większy niż pomijalny”: dolna granica 95% CI leży w marginesie.",
    forb=["efekt praktycznie istotny"],
    human="tak: brzmienie etykiety końcowej (D-H3a-33)",
)
add(
    "h3a-m2-p",
    "H3a",
    "M2: p = 0,0024.",
    value=R3["main_table"][1]["p"],
    dec=4,
    skala="p",
    src=f"{H3R} :: main_table[M2].p",
    **h3,
    estymator="M2",
)
add(
    "h3a-mde",
    "H3a",
    "Minimalny wykrywalny efekt (M2): OR ≈ 1,12; oszacowanie leży tuż nad nim.",
    value=R3["main_table"][1]["mde_or"],
    dec=2,
    skala="OR",
    src=f"{H3R} :: main_table[M2].mde_or",
    **h3,
    estymator="M2",
    caveat="Ryzyko zawyżenia (przekleństwo zwycięzcy).",
)
s2 = next(r for r in F5["sens"] if r["spec"] == "S2a")
add(
    "h3a-s2a",
    "H3a",
    "W wariancie S2a (tylko swipe'y z wersją prior_version po obu stronach) OR spada do 1,06 (95% CI 0,97–1,16), przedział obejmuje 1.",
    value=s2["or"],
    lo=s2["lo"],
    hi=s2["hi"],
    dec=2,
    estymator="M2",
    skala="OR",
    ver="v1",
    N=s2["n_obs"],
    status="pre-rejestrowane",
    src="reports/figures/data/F5.json :: sens[S2a] (z results.json)",
    weryf="json",
    fig="F5b",
    caveat="Interpretacja „utrata mocy” nie tłumaczy spadku estymaty; M3 i lme4 w S2a zgodne z wynikiem głównym.",
    human="tak: interpretacja S2a",
)
z5 = {(r["spec"], r["model"]): r for r in A3["z5"]}
rr = z5[("Z5_activity", "M2")]
add(
    "h3a-activity-m2",
    "H3a",
    "Po kontroli aktywności odbiorcy (log(1 + wysłane swipe'y)) OR (M2) spada do 1,10 (95% CI 1,02–1,18).",
    value=rr["or"],
    lo=rr["or_lo95"],
    hi=rr["or_hi95"],
    dec=2,
    estymator="M2",
    skala="OR",
    ver="v1",
    N=93717,
    status="post hoc",
    src=f"{H3A} :: z5[Z5_activity, M2]",
    weryf="json",
    fig="F5b",
    caveat="Aktywność potencjalnie endogeniczna (aktywni częściej piszą bio): kontrola sporna w obie strony.",
    human="tak: interpretacja kontroli aktywności",
)
rr = z5[("Z5_activity", "M1_lme4")]
add(
    "h3a-activity-lme4",
    "H3a",
    "W lme4 przedział po kontroli aktywności obejmuje 1: OR 1,09 (95% CI 0,99–1,21).",
    value=rr["or"],
    lo=rr["or_lo95"],
    hi=rr["or_hi95"],
    dec=2,
    estymator="GLMM, lme4",
    skala="OR",
    ver="v1",
    N=93717,
    status="post hoc",
    src=f"{H3A} :: z5[Z5_activity, M1_lme4]",
    weryf="json",
    fig="F5b",
    caveat="Wg oryginalnej reguły etykieta byłaby „nierozstrzygający”.",
    human="tak: jeden z najsilniejszych punktów do obrony",
)
rr = z5[("Z5_age_h1_activity", "M1_lme4")]
add(
    "h3a-age-activity-lme4",
    "H3a",
    "Po kontroli wieku i aktywności (lme4): OR 1,11 (95% CI 1,00–1,22).",
    value=rr["or"],
    lo=rr["or_lo95"],
    hi=rr["or_hi95"],
    dec=2,
    estymator="GLMM, lme4",
    skala="OR",
    ver="v1",
    N=93717,
    status="post hoc",
    src=f"{H3A} :: z5[Z5_age_h1_activity, M1_lme4]",
    weryf="json",
    fig="F5b",
    human="nie",
)
m4f = R3["m4"]["funnel"]
add(
    "h3a-m4-eligible",
    "H3a",
    "Analiza w obrębie odbiorcy (M4) jest niewykonalna: tylko 17 odbiorców spełnia warunek ≥ 5 swipe'ów po każdej stronie zmiany bio.",
    value=m4f["with_min_swipes_each_side"],
    kind="int",
    ver="v1",
    N=m4f["receivers_in_sample"],
    status="pre-rejestrowane",
    src=f"{H3R} :: m4.funnel.with_min_swipes_each_side",
    weryf="json",
    fig="Ograniczenia",
    caveat="Brak identyfikacji wewnątrz odbiorcy: związek może odzwierciedlać jakość lub aktywność profilu.",
    human="tak: największa luka identyfikacyjna",
)
add(
    "h3a-m4-threshold",
    "H3a",
    "Próg bramki wynosi 30 odbiorców.",
    value=m4f["gate_threshold"],
    kind="int",
    ver="v1",
    status="pre-rejestrowane",
    src=f"{H3R} :: m4.funnel.gate_threshold",
    weryf="json",
    fig="Ograniczenia",
)
add(
    "h3a-m4-receivers",
    "H3a",
    "Z 1 359 odbiorców w próbie.",
    value=m4f["receivers_in_sample"],
    kind="int",
    ver="v1",
    status="pre-rejestrowane",
    src=f"{H3R} :: m4.funnel.receivers_in_sample",
    weryf="json",
    fig="Ograniczenia",
)
m5 = R3["m5"][1]
add(
    "h3a-m5",
    "H3a",
    "Długość bio (M5): OR na podwojenie długości 1,03 (95% CI 1,00–1,06); efekt znikomy i niestabilny.",
    value=m5["or_doubling"],
    lo=m5["or_doubling_lo95"],
    hi=m5["or_doubling_hi95"],
    dec=2,
    estymator="M2",
    skala="OR na podwojenie długości",
    ver="v1",
    N=93717,
    status="pre-rejestrowane",
    src=f"{H3R} :: m5[M2].or_doubling",
    weryf="json",
    fig="Wyniki",
    forb=["dłuższe bio zwiększa szansę"],
    caveat="Bez werdyktu; główna część związku to sam fakt posiadania bio.",
)
m6 = R3["m6"]
add(
    "h3a-m6",
    "H3a",
    "Przyrost predykcyjny bio (M6): ΔAUC 0,0034 (95% CI 0,0019–0,0050); praktycznie pomijalny.",
    value=m6["d_auc"],
    lo=m6["d_auc_lo95"],
    hi=m6["d_auc_hi95"],
    dec=4,
    estymator="CV po nadawcach, bootstrap po nadawcach (B=1000)",
    skala="ΔAUC",
    ver="v1",
    N=93717,
    status="pre-rejestrowane",
    src=f"{H3R} :: m6.d_auc",
    weryf="json",
    fig="Wyniki",
    caveat="Opisowo, poza regułą werdyktu.",
)
add(
    "h3a-m6-base",
    "H3a",
    "AUC bazowy w M6: 0,633.",
    value=m6["auc_base"],
    dec=3,
    estymator="CV po nadawcach",
    skala="AUC",
    ver="v1",
    N=93717,
    status="pre-rejestrowane",
    src=f"{H3R} :: m6.auc_base",
    weryf="json",
    fig="Wyniki",
)
sn = R3["sanity"]
add(
    "h3a-sanity-ok",
    "H3a",
    "W teście na symulacji GLMM (GPBoost) SE były dostępne tylko w 12 z 20 dopasowań.",
    value=sn["n_ok"],
    kind="int",
    ver="v1",
    N=sn["n_reps"],
    status="pre-rejestrowane",
    src=f"{H3R} :: sanity.n_ok",
    weryf="json",
    fig="Ograniczenia",
    estymator="GPBoost",
    skala="liczba dopasowań",
    caveat="Wnioskowanie opiera się na lme4, który nie miał własnej walidacji; SE ok. 14% za małe w teście.",
    human="tak: zarzut o walidację SE",
)
add(
    "h3a-sanity-se-short",
    "H3a",
    "Średni SE był o 13,8% mniejszy niż empiryczne SD estymaty w teście symulacyjnym.",
    value=(1 - sn["mean_se_beta_bio"] / sn["emp_sd_beta_bio"]) * 100,
    dec=1,
    kind="pct",
    ver="v1",
    N=sn["n_ok"],
    status="pre-rejestrowane",
    src=f"{H3R} :: 1 − sanity.mean_se_beta_bio / sanity.emp_sd_beta_bio (arytmetyka)",
    weryf="json",
    fig="Ograniczenia",
    estymator="GPBoost, symulacja",
    skala="% niedoszacowania SE",
    caveat="12 z 20 dopasowań; pokrycie z 20 powtórzeń bardzo niepewne.",
    human="tak",
)
add(
    "h3a-sanity-reps",
    "H3a",
    "Z 20 powtórzeń.",
    value=sn["n_reps"],
    kind="int",
    ver="v1",
    status="pre-rejestrowane",
    src=f"{H3R} :: sanity.n_reps",
    weryf="json",
    fig="Ograniczenia",
)
add(
    "h3a-labels-rule",
    "H3a",
    "Reguła etykiet: „potwierdzony” oznacza dolną granicę 95% CI > 1 (różny od zera), nie „większy niż pomijalny”.",
    value=None,
    ver="v1",
    status="pre-rejestrowane",
    src=f"{H3A} :: z1_trace.M2.sig_pos_lo95_gt_0, lo95_above_margin=false; reports/figures/data/F5.json :: label_rule",
    weryf="json",
    fig="Metody",
    human="tak: brzmienie etykiety końcowej (D-H3a-33)",
)

# ============================================================================= H3a: S8 (płeć nadawcy)
Z3 = {(r["spec"], r["model"]): r for r in A3["z3_by_sender_sex"]}
S8I = R3["s8"]["interaction"]
S8_STATUS = "pre-rejestrowane (wrażliwość S8: prompt h3a-notebook-prompt.md, commit 5298c51, 2026-11-02; wyniki: commit e72f738, 2026-11-03)"
S8_CAVEAT = "Eksploracyjnie, bez korekty wielokrotności (wiele specyfikacji). Szczegóły testu (łączny Wald, df = 2) ustalił agent jako [default] (D-H3a-19)."
s8_common = dict(
    estymator="M2 (pooled logit, SE klastrowane dwustronnie), podpróba wg płci nadawcy",
    skala="OR",
    ver="v1",
    status=S8_STATUS,
    weryf="json",
    fig="Wyniki (H3a), T3",
    forb=["wpływ", "dotyczy tylko kobiet", "dużo większy"],
)
for sx, lab in [("F", "nadawców-kobiet"), ("M", "nadawców-mężczyzn")]:
    r = Z3[(f"Z3_{sx}", "M2")]
    add(
        f"h3a-s8-or-{sx}",
        "H3a",
        f"Niepuste bio odbiorcy a prawy swipe wśród {lab} (M2): OR {rnd(r['or'], 2).replace('.', ',')} (95% CI {rnd(r['or_lo95'], 2).replace('.', ',')}–{rnd(r['or_hi95'], 2).replace('.', ',')}).",
        value=r["or"],
        lo=r["or_lo95"],
        hi=r["or_hi95"],
        dec=2,
        N=r["n_obs"],
        src=f"{H3A} :: z3_by_sender_sex[spec=Z3_{sx}, model=M2] (identyczne z {H3R} :: s8.strata.{sx}.M2)",
        caveat=S8_CAVEAT + f" Nadawców: {r['n_senders']}; etykieta wg reguły: {r['label']}.",
        human="tak: interpretacja różnicy między płciami jest eksploracyjna",
        **s8_common,
    )
add(
    "h3a-s8-interaction-coef",
    "H3a",
    "Współczynnik interakcji has_bio × płeć nadawcy (M względem F, skala log OR): −0,18.",
    value=S8I["coef"][0],
    dec=2,
    sign=True,
    N=93717,
    src=f"{H3R} :: s8.interaction.coef[has_bio:sender_sex=M]; se = {S8I['se'][0]:.3f}",
    caveat=S8_CAVEAT + " Plik z interakcją to results.json (nie audit_results.json).",
    human="tak: interakcja na skali logitowej; nie sprawdzono skali addytywnej",
    **{
        **s8_common,
        "estymator": "pooled logit z interakcją, SE klastrowane dwustronnie",
        "skala": "log OR",
    },
)
add(
    "h3a-s8-interaction-p",
    "H3a",
    "Łączny test Walda interakcji (df = 2): p = 0,020.",
    value=S8I["p"],
    dec=3,
    N=93717,
    src=f"{H3R} :: s8.interaction.p (wald_chi2 = {S8I['wald_chi2']:.4f}, df = {S8I['df']})",
    caveat=S8_CAVEAT,
    human="tak",
    **{**s8_common, "estymator": "łączny test Walda, pooled logit", "skala": "p"},
)
add(
    "h3a-s8-interaction-chi2",
    "H3a",
    "Statystyka χ² testu interakcji.",
    value=S8I["wald_chi2"],
    dec=2,
    N=93717,
    src=f"{H3R} :: s8.interaction.wald_chi2",
    caveat=S8_CAVEAT,
    **{**s8_common, "estymator": "łączny test Walda", "skala": "χ²"},
)
zo = Z3[("Z3_O", "M2")]
add(
    "h3a-s8-O-senders",
    "H3a",
    "Grupa płci O: 28 nadawców, nie interpretowana (zbyt mało danych).",
    value=zo["n_senders"],
    kind="int",
    N=zo["n_obs"],
    src=f"{H3A} :: z3_by_sender_sex[Z3_O].n_senders; {H3R} :: s8.strata.O.skipped",
    caveat="Poniżej progu S8 (≥ 30 nadawców i ≥ 100 prawych); S8 pominął warstwę O, wynik pochodzi z audytu Z3 (M2 OR 1,27, CI obejmuje 1; M3 nie zbiega). Nie interpretowana.",
    **{
        **s8_common,
        "status": "nie interpretowana (post hoc audyt Z3)",
        "estymator": "M2",
        "skala": "liczba nadawców",
    },
)
add(
    "h3a-s8-O-swipes",
    "H3a",
    "Grupa płci O: 855 swipe'ów, nie interpretowana.",
    value=zo["n_obs"],
    kind="int",
    N=zo["n_obs"],
    src=f"{H3A} :: z3_by_sender_sex[Z3_O].n_obs",
    caveat="Nie interpretowana.",
    **{
        **s8_common,
        "status": "nie interpretowana (post hoc audyt Z3)",
        "estymator": "M2",
        "skala": "liczba swipe'ów",
    },
)
add(
    "h3a-s8-sentence",
    "H3a",
    "Związek wydaje się silniejszy wśród nadawców-kobiet; to wynik eksploracyjny, bez korekty wielokrotności.",
    value=None,
    ver="v1",
    status=S8_STATUS,
    src=f"{H3A} :: z3_by_sender_sex; {H3R} :: s8",
    weryf="json",
    fig="Wyniki (H3a)",
    forb=["wpływ", "dotyczy tylko kobiet", "dużo większy"],
    caveat=S8_CAVEAT + " CI wśród nadawców-mężczyzn obejmuje 1, ale to nie dowodzi braku związku.",
    human="tak: eksploracyjne",
)

# ============================================================================= OGRANICZENIA WSPÓLNE
add(
    "lim-g1",
    "dane",
    "Ekspozycję wyznacza feed o nieznanym działaniu (G1): wyniki to zachowanie warunkowe na ekspozycji, nie preferencje ani przyczyny.",
    value=None,
    src="notebooks/h2_demographics.md l. 29; docs/aggregation/*; reports/figures/captions.md",
    weryf="notebook",
    fig="Ograniczenia",
    forb=FORB_COMMON,
)
add(
    "lim-right-swipe",
    "dane",
    "Prawy swipe nie jest decyzją o najmie ani matchem.",
    value=None,
    src="docs/data-statement.md (Known limitations); H1 notatka §6(a)",
    weryf="tylko-notatka",
    fig="Ograniczenia",
)
add(
    "lim-one-reviewer",
    "dane",
    "Tagi klasyfikował jeden recenzent, a specyfikację zmieniano po obejrzeniu wyników (audyt, walidacja tagów).",
    value=None,
    src="docs/aggregation/h1-notatka-do-preprintu.md §9; docs/tag-validation/decisions.md",
    weryf="tylko-notatka",
    fig="Ograniczenia",
    human="tak",
)
add(
    "lim-data-version",
    "dane",
    "Graf liczono na wersji danych v0 (plik niezweryfikowany względem v0 i v1); H1, H2 i H3a używają v1. Wersje różnią się tylko kolumnami pochodnymi od tagów.",
    value=None,
    ver="v0/v1",
    src="reports/figures/captions.md F1/F4/F6; docs/data-contract-v1.md; reports/h1/v1_diff_vs_v0.json",
    weryf="json",
    fig="Dane, Ograniczenia",
    human="tak: SHA parquetu grafu (1f0bb5b1…) nie pasuje do v0 ani v1",
)


# ----------------------------------------------------------------------------- write
def strip(d):
    return {k: v for k, v in d.items() if not k.startswith("_")}


ids = [c["id"] for c in CLAIMS]
assert len(ids) == len(set(ids)), "duplicate ids"

OUT.mkdir(parents=True, exist_ok=True)
(OUT / "claims.yaml").write_text(
    "# Generated by scripts/extract_claims.py. Full precision in `wartosc`/`ci`; rounded forms in `makro_*`.\n"
    + yaml.safe_dump([strip(c) for c in CLAIMS], allow_unicode=True, sort_keys=False, width=110)
)


# ---- claims.md
def esc(s):
    return str(s).replace("|", "\\|").replace("\n", " ")


lines = [
    "# Rejestr twierdzeń (preprint)",
    "",
    "Plik generowany przez `scripts/extract_claims.py` z `reports/`, `data/interim/` (cache) i notebooków. Pełna precyzja jest w `claims.yaml`. "
    "Nie edytuj ręcznie: zmień źródło lub skrypt i uruchom `uv run --frozen python scripts/extract_claims.py`.",
    "",
    "## Reguły zaokrągleń (tekst)",
    "",
    "- OR i ΔLL: 2 miejsca po przecinku. logLoss: 4 miejsca (dokładność źródła). κ i AUC: 3 miejsca, różnice AUC: 4.",
    "- Odsetki i p.p.: 1 miejsce. Przecinek dziesiętny. Zaokrąglanie *half-up* na zapisie dziesiętnym wartości z cache (nie na zapisie binarnym).",
    "- Wygrywa cache. Przykład: stawka F→F w cache to 20,046…%, czyli „20,0%” (nie 20,1%).",
    "- CI w nawiasie: `(95% CI: dół; góra)`; dla κ w walidacji tagów jest to 90% CI (tak w źródle).",
    "",
    "## Statystyki rejestru",
    "",
]


cs = Counter(c["weryfikacja"] for c in CLAIMS)
lines.append(
    f"- Liczba wpisów: {len(CLAIMS)}; weryfikacja: " + ", ".join(f"{k}: {v}" for k, v in cs.items())
)
lines.append("")
lines.append("## Tabela rejestru")
lines.append("")
lines.append(
    "| id | strumień | wartość (tekst) | wersja | status | weryfikacja | do weryfikacji człowiek |"
)
lines.append("|---|---|---|---|---|---|---|")
for c in CLAIMS:
    lines.append(
        f"| `{c['id']}` | {c['strumien']} | {esc(c['makro_plain']) or '(zdanie bez liczby)'} | {c['wersja_danych']} | {c['status']} | {c['weryfikacja']} | {esc(c['do_weryfikacji_przez_czlowieka'])} |"
    )
lines += [
    "",
    "## Mapa makro → treść (co edytuje zespół)",
    "",
    "W LaTeX: `\\claim{id}` (wartość z CI), `\\claimv{id}` (sama wartość), `\\claimci{id}` (sam przedział). "
    "Treść makra zmienia się tylko przez rejestr (`claims.yaml`) i `scripts/build_claims_tex.py`.",
    "",
    "| makro | wartość (`\\claimv`) | pełne (`\\claim`) | przedział (`\\claimci`) |",
    "|---|---|---|---|",
]
for c in CLAIMS:
    if c["wartosc"] is None:
        continue
    lines.append(
        f"| `\\claim{{{c['id']}}}` | {esc(c['makro_plain_v'])} | {esc(c['makro_plain'])} | {esc(c['makro_plain_ci'])} |"
    )
lines += [
    "",
    "## Pozycje wykluczone z tekstu (widoczne tylko w notatkach lub `[własne]`)",
    "",
    "Nie wprowadzam ich do szkicu bez jawnej zgody zespołu.",
    "",
    "- 65% wyświetlanych *profili* z pasma 18–20 (G13, karta/notatki). Zastąpione wartością z cache dla *swipe'ów* (`d-share-1820`).",
    "- Zgodność ważona zadania B bez tagu `cooking` = 95,6% oraz 95,1% przy traktowaniu `unclear` jako wstrzymania się (`decisions.md`, notatka H1).",
    "- OR dla F→M 0,42 i M→F 1,65 w H1 (notatka H1, H1-04); zależność ΔLL wieku od `sex_pair` (731 → 406, v0).",
    "- Różnica luk w p.p. **z CI**; wartość 1,8 p.p. z notatki (11,5 vs 9,7) pochodzi z `[własne]`. W rejestrze jest tylko punktowa różnica z F2.json (1,9 p.p. z niezaokrąglonych luk).",
    "- Hipoteza o niedoszacowaniu wieku przez błąd klasyfikacji pasma (`[własne]`, H2).",
    "- Nachylenie logitu stawek 18–20 (≈ 0,4–0,5 na pasmo) i `exp(2h)` ≈ 1,97 z FE nadawcy (`[własne]`, H2).",
    "- Liczby GLMM dla H2 (π 3,91, h 1,39, OR na pasmo 0,49) i CV H2 (AUC 0,59/0,63): są w notebooku H2 i cache, ale nie weszły do rejestru ze względu na budżet stron; do dodania na życzenie.",
    "- Z3 (płeć nadawcy w H3a), Z8 (jakość bio), A1–A5, 12 scenariuszy H1 (zakresy ΔLL): poza rejestrem (dodatek).",
    "- Liczba epok (100 zamiast 300), siatka hiperparametrów, MPS: tylko podpis F1 i notatka grafu. W tekście: „skrócony trening”, bez liczb.",
    "- 74–81% braków w polach stylu życia jest w tekście notebooka H3a (`d-lifestyle-missing`, bez wartości liczbowej w makrze).",
    "- Wynik walidacji w P2 dla M0, M2, M3: brak w pliku (tylko M1).",
    "",
]
lines += ["", "## Szczegóły wpisów", ""]
for c in CLAIMS:
    lines += [
        f"### `{c['id']}` ({c['strumien']})",
        "",
        f"- **Treść dozwolona:** {c['tresc_dozwolona']}",
        f"- **Wartość / CI:** {c['wartosc']}"
        + (f" / [{c['ci']['lo']}, {c['ci']['hi']}] ({c['ci']['poziom']}%)" if c["ci"] else ""),
        f"- **Estymator, skala:** {c['estymator'] or '—'}; {c['skala'] or '—'}",
        f"- **Próba N, dane:** {c['proba_N']}; {c['wersja_danych']}",
        f"- **Status:** {c['status']}; **weryfikacja:** {c['weryfikacja']}",
        f"- **Źródło:** {c['zrodlo']}",
        f"- **Figura/tabela:** {c['figura_lub_tabela'] or '—'}",
        f"- **Zakazane sformułowania:** {', '.join(c['zakazane_sformulowania']) or '—'}",
        f"- **Zastrzeżenie:** {c['zastrzezenie'] or '—'}",
        f"- **Do weryfikacji przez człowieka:** {c['do_weryfikacji_przez_czlowieka']}",
        "",
    ]
(OUT / "claims.md").write_text("\n".join(lines))
print(f"{len(CLAIMS)} claims; verification: {dict(cs)}")

# ----------------------------------------------------------------------------- self-check
bad = []
for c in CLAIMS:
    if c["wartosc"] is None:
        continue
    plain = c["makro_plain"].replace(" ", "")
    for tok in re.findall(r"\d+,\d+", c["tresc_dozwolona"].replace(" ", "")):
        if tok not in plain:
            bad.append((c["id"], tok, c["makro_plain"]))
for b in bad:
    print("TRESC/MACRO MISMATCH:", b)
