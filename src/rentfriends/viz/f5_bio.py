# ruff: noqa: E501
"""F5: bio carefulness (H3a). (a) OR of has_bio for M1 (lme4 GLMM), M2 (pooled logit), M3 (sender FE);
(b) sensitivity of M2. Reads `reports/h3a/audit_results.json` and `reports/h3a/results.json`."""

from __future__ import annotations

import matplotlib.pyplot as plt

from . import sources as src
from . import style as st

FIG_ID = "F5"
NAME = "F5_bio_carefulness"
SOURCE = "reports/h3a/audit_results.json (z1_trace, z3_by_sender_sex, z5), reports/h3a/results.json (sensitivity_table, a5, s8)"
TITLE = "Bio wiąże się z nieco wyższą stawką prawych swipe'ów, wielkość niepewna"

MAIN = [
    ("M1_lme4", "M1: GLMM (lme4)", "o", st.PURPLE_INK),
    ("M2", "M2: pooled, SE dwustronne", "s", st.BLUE),
    ("M3", "M3: FE nadawcy", "^", st.GRAY),
]
SENS_SPECS = ["S1", "S2a", "S2b", "S3", "S4", "S5", "S6", "S7"]
Z5 = [
    ("Z5_activity", "kontrola aktywności odbiorcy"),
    ("Z5_age_h1_activity", "wiek + aktywność"),
    ("Z5_tags_v1", "słownik tagów v1"),
]
HIGHLIGHT = {"S2a", "Z5_activity"}
SEX = [
    ("Z3_F", "nadawcy F", "o", st.PURPLE_INK),
    ("Z3_M", "nadawcy M", "v", st.BLUE),
]


def load() -> dict:
    a = src.json_file("reports/h3a/audit_results.json")
    r = src.json_file("reports/h3a/results.json")
    tr = a["z1_trace"]
    main = []
    for key, label, _mk, _col in MAIN:
        t = tr[key]
        main.append(
            {
                "model": key,
                "label": label,
                "or": t["or"],
                "lo": t["or_lo95"],
                "hi": t["or_hi95"],
                "tag": t["label"],
            }
        )
    margin = (tr["M2"]["margin_or_lo"], tr["M2"]["margin_or_hi"])
    ame = r["a5"]["strata"]["all"]["diff"]
    sens = []
    for row in r["sensitivity_table"]:
        if row["model"] == "M2" and row["spec"] in SENS_SPECS:
            sens.append(
                {
                    "spec": row["spec"],
                    "label": row["spec"],
                    "or": row["or"],
                    "lo": row["or_lo95"],
                    "hi": row["or_hi95"],
                    "n_obs": row["n_obs"],
                    "tag": row["label"],
                }
            )
    order = {s: i for i, s in enumerate(SENS_SPECS)}
    sens.sort(key=lambda d: order[d["spec"]])
    z5 = {(x["spec"], x["model"]): x for x in a["z5"]}
    for spec, label in Z5:
        x = z5[(spec, "M2")]
        sens.append(
            {
                "spec": spec,
                "label": label,
                "or": x["or"],
                "lo": x["or_lo95"],
                "hi": x["or_hi95"],
                "n_obs": x["n_obs"],
                "tag": x["label"],
            }
        )
    z3 = {(x["spec"], x["model"]): x for x in a["z3_by_sender_sex"]}
    strata = []
    for spec, label, _mk, _col in SEX:
        x = z3[(spec, "M2")]
        strata.append(
            {
                "sender_sex": spec[-1],
                "label": f"{label} (n = {x['n_senders']})",
                "or": x["or"],
                "lo": x["or_lo95"],
                "hi": x["or_hi95"],
                "n_obs": x["n_obs"],
                "n_senders": x["n_senders"],
            }
        )
    o = z3[("Z3_O", "M2")]
    inter = r["s8"]["interaction"]
    return {
        "main": main,
        "margin_or": list(margin),
        "sex_strata": {
            "model": "M2 (pooled logit, SE dwustronne)",
            "rows": strata,
            "group_O_omitted": {"n_senders": o["n_senders"], "n_obs": o["n_obs"]},
            "interaction": {
                "test": "łączny test Walda has_bio × płeć nadawcy (M, O; ref. F)",
                "wald_chi2": inter["wald_chi2"],
                "df": inter["df"],
                "p": inter["p"],
            },
            "status": "eksploracyjne; interakcja zaplanowana jako S8 (decision-log D-H3a-19/28), estymaty w warstwach z audytu Z3 (post hoc, D-H3a-38); bez korekty wielokrotności",
        },
        "ame_pp": {"est": ame["pct"], "lo": ame["lo95"], "hi": ame["hi95"]},
        "sens_baseline_M2": next(m for m in main if m["model"] == "M2"),
        "sens": sens,
        "n": a["n_main"],
        "data_version": "v1",
        "status": "pre-rejestrowane (reguła i modele M1–M3); wrażliwość S1–S7 pre-rejestrowana, kontrola aktywności i słownik tagów post hoc (audyt)",
        "label_rule": "„potwierdzony” = dolna granica 95% CI > 1 (różny od zera), nie „większy niż pomijalny”",
        "source": SOURCE,
    }


def _fmt(d: dict) -> str:
    return f"{st.pl(d['or'], 2)} ({st.pl(d['lo'], 2)}–{st.pl(d['hi'], 2)})"


def _forest(ax, rows, styles, s, margin, lo, hi, label_col=True):
    n = len(rows)
    ax.axvspan(margin[0], margin[1], color=st.HAIR, alpha=0.55, lw=0, zorder=0)
    for i, (d, (mk, col, ms_mult)) in enumerate(zip(rows, styles, strict=True)):
        y = n - 1 - i
        ax.errorbar(
            d["or"],
            y,
            xerr=[[d["or"] - d["lo"]], [d["hi"] - d["or"]]],
            fmt=mk,
            color=col,
            lw=s["lw"],
            ms=s["ms"] * ms_mult,
            capsize=s["cap"],
            mec="white",
            mew=0.8,
            zorder=3,
        )
        ax.text(
            1.03,
            y,
            _fmt(d),
            transform=ax.get_yaxis_transform(),
            va="center",
            ha="left",
            fontsize=s["small"],
            clip_on=False,
        )
    st.or_axis(ax, lo, hi, ticks=(0.9, 1, 1.1, 1.2, 1.3, 1.4))
    ax.set_ylim(-0.6, n - 0.4)
    ax.set_yticks([n - 1 - i for i in range(n)], [d["label"] for d in rows])
    ax.tick_params(axis="y", length=0, labelcolor=st.INK)
    ax.grid(axis="y", visible=False)


def draw(data: dict, variant: st.Variant):
    st.apply(variant)
    s = st.sizes(variant)
    if variant == "paper":
        W, LM, AW, RP, TM, G, BM = st.PAPER_FULL_W, 1.75, 2.55, 0.2, 0.3, 0.45, 1.0
    else:
        W, LM, AW, RP, TM, G, BM = 13.333, 3.6, 5.8, 0.25, 0.95, 0.45, 1.35
    na, nb = len(data["main"]), len(data["sens"])
    nc = len(data["sex_strata"]["rows"])
    ha, hb, hc = na * RP, nb * RP, nc * RP
    H = BM + hc + G + hb + G + ha + TM
    if variant == "slide":  # keep 16:9: spare height goes to the bottom margin
        BM += 7.5 - H
        H = 7.5
    fig = plt.figure(figsize=(W, H))
    yc = BM
    yb = yc + hc + G
    ya = yb + hb + G

    def axes(y0, h):
        return fig.add_axes((LM / W, y0 / H, AW / W, h / H))

    axa, axb, axc = axes(ya, ha), axes(yb, hb), axes(yc, hc)
    lo, hi = 0.85, 1.42
    _forest(axa, data["main"], [(m[2], m[3], 1.3) for m in MAIN], s, data["margin_or"], lo, hi)
    sty_b = []
    for d in data["sens"]:
        if d["spec"] in HIGHLIGHT:
            sty_b.append(("D", st.CORAL, 1.3))
        else:
            sty_b.append(("o", st.PURPLE_INK, 1.15))
    _forest(axb, data["sens"], sty_b, s, data["margin_or"], lo, hi)
    # baseline of panel b: main M2 estimate
    m2 = data["sens_baseline_M2"]["or"]
    axb.axvline(m2, color=st.BLUE, ls=(0, (4, 2)), lw=s["lw"] * 0.7, zorder=1)
    sex_rows = data["sex_strata"]["rows"]
    _forest(axc, sex_rows, [(m[2], m[3], 1.3) for m in SEX], s, data["margin_or"], lo, hi)
    for ax_ in (axa, axb):
        ax_.tick_params(labelbottom=False)
    axc.set_xlabel("OR prawego swipe'a dla niepustego bio (skala log)")
    axa.text(
        data["margin_or"][1] + 0.01,
        na - 0.35,
        "margines praktycznego zera (OR 0,905–1,105)",
        fontsize=s["small"],
        color=st.GRAY,
        va="bottom",
        ha="left",
        clip_on=False,
    )
    ame = data["ame_pp"]
    axa.text(
        1.03,
        -1.1,
        f"AME (M2): {st.pl(ame['est'], 2)} p.p. ({st.pl(ame['lo'], 2)}–{st.pl(ame['hi'], 2)})",
        transform=axa.get_yaxis_transform(),
        fontsize=s["small"],
        color=st.INK,
        va="top",
        ha="left",
    )
    axb.text(
        m2, nb - 0.35, "M2 główny", color=st.BLUE, fontsize=s["small"], ha="center", va="bottom"
    )
    fig.text(
        0.0,
        (ya + ha + 0.1) / H,
        "a  Model główny (3 estymatory)",
        fontweight="bold",
        fontsize=s["font"],
        va="bottom",
    )
    fig.text(
        0.0,
        (yb + hb + 0.1) / H,
        "b  Wrażliwość M2",
        fontweight="bold",
        fontsize=s["font"],
        va="bottom",
    )
    fig.text(
        0.0,
        (yc + hc + 0.1) / H,
        "c  Płeć nadawcy, M2 (eksploracyjnie)",
        fontweight="bold",
        fontsize=s["font"],
        va="bottom",
    )
    sx = data["sex_strata"]
    note1 = "Eksploracyjne; interakcja zaplanowana jako S8, estymaty w warstwach z audytu (post hoc); bez korekty wielokrotności."
    note2 = (
        f"Grupa O pominięta (n nadawców = {sx['group_O_omitted']['n_senders']}). "
        f"p interakcji has_bio × płeć nadawcy (test Walda, df = {sx['interaction']['df']}) = {st.pl(sx['interaction']['p'], 3)}."
    )
    y2, y1 = (0.33, 0.57) if variant == "slide" else (0.08, 0.26)
    for txt, yy in ((note1, y1), (note2, y2)):
        fig.text(
            0.01 if variant == "slide" else 0.0,
            yy / H,
            txt,
            fontsize=s["small"],
            color=st.GRAY,
            va="bottom",
            ha="left",
        )
    if variant == "slide":
        st.add_title(fig, variant, TITLE)
        st.footnote(
            fig,
            variant,
            f"N = {st.pl_int(data['n'])}; przedziały 95%; reguła pre-rejestrowana, kontrola aktywności i słownik tagów post hoc; związek, nie efekt. Dane: v1.",
        )
    return fig


def build(variant: st.Variant, write: bool = True):
    data = load()
    fig = draw(data, variant)
    paths = st.save(fig, NAME, variant)
    if write:
        st.write_data(FIG_ID, {"figure": FIG_ID, **data})
    return paths, data
