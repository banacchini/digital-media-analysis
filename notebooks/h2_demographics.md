# H2: płeć i wiek a prawy swipe

## O co pytamy (po ludzku)

W aplikacji osoba **A** widzi profil osoby **B** i przesuwa go w prawo (zainteresowana) albo w lewo
(nie). H2 pyta: **czy płeć i wiek A oraz B wiążą się z tym, czy A przesunie w prawo?**

Chcemy odpowiedzieć liczbami z przedziałem niepewności, a nie samymi procentami. Główna miara to
**iloraz szans (OR)**:

| OR | znaczenie |
|---|---|
| 1 | cecha odbiorcy nic nie zmienia |
| 2 | szansa na prawy swipe jest ok. 2 razy większa |
| 0,5 | szansa jest ok. 2 razy mniejsza |

**Szansa to nie prawdopodobieństwo.** Gdy rzadko swipe'uje się w prawo (tu ok. 21%), OR 2 daje mniej
niż dwukrotnie większe prawdopodobieństwo. Dlatego obok OR podajemy punkty procentowe (p.p.).

## Status: eksploracyjny

Macierz płci (kto swipe'uje kogo) widzieliśmy w EDA, **zanim** napisaliśmy H2 (D17). Wynik oznacza
„zaobserwowaliśmy związek", a nie „potwierdziliśmy hipotezę". Zmiany z audytu (listopad 2026) są
oznaczone jako *pre-rejestrowane* albo *post hoc (audyt)* w `docs/h2/audit-fixes-2026-11-10.md`.

## Jednostka i zmienna wynikowa

Jeden wiersz to jeden swipe A→B na profil. Zmienna wynikowa to `y_right` (1 = prawy, 0 = lewy).
Wszystko poniżej opisuje zachowanie **uwarunkowane ekspozycją**: widzimy tylko profile, które feed
pokazał (G1), a jego reguł nie znamy.

## Decyzje zespołu zastosowane tutaj

(`docs/prompts/m1-generation-plan.md`)
- cechy osoby bierzemy z wersji profilu **z dnia swipe'a**, z flagą źródła (D7),
- konta z miastem Hyderabad wyrzucamy (D10),
- płeć `O` to osobna kategoria w macierzy (D8) i **poza modelami głównymi** (G16); pasma wieku 27+
  łączymy w jedno (D9),
- w analizie głównej **nie** wykluczamy kont skrajnych ani mało aktywnych (D6),
- bez progu „bliskie zeru" i bez modelu dwuetapowego (D17).

## Dwa estymatory i które OR są które (D18, Z3)

- **Populacyjny (pooled):** zwykła regresja logistyczna z błędami standardowymi klastrowanymi po
  nadawcy i odbiorcy. OR opisuje „przeciętną parę".
- **Warunkowy (GLMM):** model z losowymi wyrazami wolnymi nadawcy i odbiorcy. OR opisuje „tę samą
  parę nadawca-odbiorca". Nadawcy bardzo różnią się chęcią swipe'owania (wariancja efektu nadawcy
  ok. 7,9), więc OR warunkowe są **znacznie dalej od 1** niż populacyjne. **Nie porównujemy OR z
  różnych estymatorów bez tego zastrzeżenia**, a przy każdym OR podajemy, który to estymator.
- Błędy standardowe GLMM: gdy GPBoost zbiega, ale nie zwraca SE (D-H3a-26), dopasowujemy model w `lme4` (R, `glmer`, nAGQ = 0). Źródło jest podane przy każdym wyniku.

## Prywatność

Używamy tylko `sex`, `age_band`, `city` i pól swipe'ów. Pole `bio` nie jest wczytywane ani pokazywane.
Do raportu idą tylko liczby zbiorcze; komórki z mniej niż 5 nadawcami są ukryte (`data/README.md`, G12).

## Cache i wykresy

Ciężkie obliczenia (GLMM, bootstrap, walidacja) są w `data/interim/h2/` (poza gitem), a wykresy
tylko je czytają z `rentfriends.h2_figs`. Żeby zmienić styl wykresów, edytuj `h2_figs.STYLE` albo
funkcje rysujące i uruchom komórki wykresów. Nic się nie przelicza. Po zmianie kodu analiz podnieś
`CODE_VERSION` w `h2_cache.py` albo wywołaj `cache.clear()`.


```python
%load_ext autoreload
%autoreload 2

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from rentfriends import h2, h2_audit, h2_figs
from rentfriends.h2_cache import Cache
from rentfriends.synthetic import make_synthetic_tables

pd.set_option("display.width", 180)
pd.set_option("display.max_columns", 30)
pd.set_option("display.float_format", lambda v: f"{v:.3f}")

SEED = 20261102  # fixed for bootstrap, permutations and CV folds
N_BOOT = 1000  # bootstrap / permutation replicates
DATA_DIR = Path("../data/processed")
REQUIRED = ["users", "swipes", "profile_history"]
H1_V1 = DATA_DIR / "h1_analysis_dataset_v1.parquet"  # read only, for the age bridge to H1
```

## 1. Wczytanie danych


```python
USE_REAL = all((DATA_DIR / f"{t}.parquet").exists() for t in REQUIRED)
if USE_REAL:
    tables = h2.load_tables(DATA_DIR)
    CACHE = Cache("../data/interim/h2")
    print("PRAWDZIWE DANE z", DATA_DIR.resolve())
else:
    import tempfile

    tables, truth = make_synthetic_tables(n_users=1500, swipes_per_user=60, seed=SEED % 1000)
    CACHE = Cache(tempfile.mkdtemp(prefix="h2_synthetic_"))
    print("!" * 70)
    print("DANE SYNTETYCZNE: nie znaleziono prawdziwych danych.")
    print("Liczby poniżej tylko testują kod i nic nie mówią o RentFriends.")
    print("!" * 70)

print(
    f"użytkownicy: {len(tables.users)}, swipe'y: {len(tables.swipes)}, "
    f"wersje profili: {len(tables.profile_history)}"
)
```

    PRAWDZIWE DANE z /home/dominik/projects/wust/sem2/umc/data/processed
    użytkownicy: 2065, swipe'y: 116414, wersje profili: 4508


## 2. Tabela do analizy i filtry

**Co tu się dzieje:** z surowych swipe'ów zostawiamy tylko swipe'y na profile (bez swipe'ów na ogłoszenia
mieszkań i bez swipe'ów na samego siebie), wyrzucamy konta z Hyderabadu i każdemu swipe'owi
przypisujemy płeć i wiek nadawcy oraz odbiorcy **z dnia swipe'a**.

Poniższy lejek pokazuje, ile swipe'ów tracimy na każdym kroku (G6, G7, G10).


```python
df = h2.build_swipe_table(tables)  # main: as-of features (D7), no Hyderabad (D10)

raw = tables.swipes
profile = raw[(raw["target_type"] == "profile") & raw["target_user_key"].notna()]
profile = profile[profile["user_key"] != profile["target_user_key"]]
funnel = pd.Series(
    {
        "wszystkie swipe'y": len(raw),
        "swipe'y na profile (bez swipe'ów na siebie)": len(profile),
        "po wyrzuceniu Hyderabadu (D10)": len(df),
        "znana płeć obu stron": int(df["same_sex"].notna().sum()),
        "...i znane pasmo wieku obu stron": int(df["same_band"].notna().sum()),
        "...płeć F lub M po obu stronach (model Z1, bez O)": int(
            (df["sender_sex"].isin(["F", "M"]) & df["receiver_sex"].isin(["F", "M"])).sum()
        ),
    },
    name="swipe'y",
)
display(funnel.to_frame())

print(
    f"nadawcy: {df['sender'].nunique()}, odbiorcy: {df['receiver'].nunique()}, "
    f"ogólny odsetek prawych swipe'ów = {df['y_right'].mean():.3f}"
)
print()
print("Skąd pochodzi wersja profilu (D7, na poziomie pary):")
display(df["asof_source"].value_counts(normalize=True).to_frame("udział"))
print(
    f"Konta skrajne (same prawe albo same lewe, >= {h2.MIN_SWIPES_ACTIVE} swipe'ów) "
    f"zostają w analizie głównej (D6): {df.loc[df['sender_extreme'], 'sender'].nunique()} kont, "
    f"{int(df['sender_extreme'].sum())} swipe'ów"
)
```


<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>swipe'y</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>wszystkie swipe'y</th>
      <td>116414</td>
    </tr>
    <tr>
      <th>swipe'y na profile (bez swipe'ów na siebie)</th>
      <td>95144</td>
    </tr>
    <tr>
      <th>po wyrzuceniu Hyderabadu (D10)</th>
      <td>94295</td>
    </tr>
    <tr>
      <th>znana płeć obu stron</th>
      <td>94295</td>
    </tr>
    <tr>
      <th>...i znane pasmo wieku obu stron</th>
      <td>93717</td>
    </tr>
    <tr>
      <th>...płeć F lub M po obu stronach (model Z1, bez O)</th>
      <td>91598</td>
    </tr>
  </tbody>
</table>
</div>


    nadawcy: 1544, odbiorcy: 1363, ogólny odsetek prawych swipe'ów = 0.205

    Skąd pochodzi wersja profilu (D7, na poziomie pary):



<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>udział</th>
    </tr>
    <tr>
      <th>asof_source</th>
      <th></th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>prior_version</th>
      <td>0.503</td>
    </tr>
    <tr>
      <th>first_version</th>
      <td>0.489</td>
    </tr>
    <tr>
      <th>users_current</th>
      <td>0.008</td>
    </tr>
  </tbody>
</table>
</div>


    Konta skrajne (same prawe albo same lewe, >= 10 swipe'ów) zostają w analizie głównej (D6): 347 kont, 15968 swipe'ów


## 2a. Obliczenia (z cache)

**Co tu się dzieje:** jedna komórka liczy (albo wczytuje z `data/interim/h2/`) wszystko, co jest
niżej: macierze, modele GLMM i pooled, walidację. Pierwszy przebieg trwa kilkanaście minut (głównie
`lme4`), kolejne są natychmiastowe. Wynikiem jest słownik `R` z samymi agregatami.


```python
h1_df = pd.read_parquet(H1_V1) if H1_V1.exists() else None
R = h2_audit.run_all(df, h1_df, CACHE, tables=tables, n_boot=N_BOOT, seed=SEED)
print(R["sizes"])
```

    or_crude: cache
    or_adjusted: cache
    perm: cache
    sensitivity: cache
    old_cv: cache
    z1_matrix: cache
    z1_fit_bare: cache
    z1_fe_bare: cache
    z1_fit_controls: cache
    z1_fe_controls: cache
    z2_matrix: cache
    z2_models: cache
    z2_bridge: cache
    z4_oof_sender: cache
    z4_cv_sender: cache
    z4_oof_receiver: cache
    z4_cv_receiver: cache
    {'rows': 94295, 'z1_bare': 91598, 'z1_controls': 91121, 'age': 93717}


## 2a. Obliczenia (z cache)

**Co tu się dzieje:** jedna komórka liczy (albo wczytuje z `data/interim/h2/`) wszystko, co jest
niżej: macierze, modele GLMM i pooled, walidację. Pierwszy przebieg trwa kilkanaście minut (głównie
`lme4`), kolejne są natychmiastowe. Wynikiem jest słownik `R` z samymi agregatami.


```python
matrix = R["z1_matrix"]
tbl = matrix.assign(
    cell=lambda t: t["sender_sex"] + " -> " + t["receiver_sex"],
    ci=lambda t: t.apply(
        lambda r: "" if pd.isna(r["rate"]) else f"[{r['ci_low']:.3f}, {r['ci_high']:.3f}]", axis=1
    ),
)[["cell", "n", "k", "rate", "ci"]]
tbl.columns = [
    "komórka (nadawca -> odbiorca)",
    "n swipe'ów",
    "n prawych",
    "odsetek prawych",
    "przedział (bootstrap po nadawcach)",
]
display(tbl.set_index("komórka (nadawca -> odbiorca)"))
fig = h2_figs.sex_matrix(R)
plt.show()
```


<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>n swipe'ów</th>
      <th>n prawych</th>
      <th>odsetek prawych</th>
      <th>przedział (bootstrap po nadawcach)</th>
    </tr>
    <tr>
      <th>komórka (nadawca -&gt; odbiorca)</th>
      <th></th>
      <th></th>
      <th></th>
      <th></th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>F -&gt; F</th>
      <td>32101</td>
      <td>6435</td>
      <td>0.200</td>
      <td>[0.174, 0.230]</td>
    </tr>
    <tr>
      <th>F -&gt; M</th>
      <td>17242</td>
      <td>1469</td>
      <td>0.085</td>
      <td>[0.062, 0.111]</td>
    </tr>
    <tr>
      <th>F -&gt; O</th>
      <td>958</td>
      <td>107</td>
      <td>0.112</td>
      <td>[0.085, 0.141]</td>
    </tr>
    <tr>
      <th>M -&gt; F</th>
      <td>24857</td>
      <td>7358</td>
      <td>0.296</td>
      <td>[0.248, 0.345]</td>
    </tr>
    <tr>
      <th>M -&gt; M</th>
      <td>17398</td>
      <td>3467</td>
      <td>0.199</td>
      <td>[0.162, 0.240]</td>
    </tr>
    <tr>
      <th>M -&gt; O</th>
      <td>840</td>
      <td>157</td>
      <td>0.187</td>
      <td>[0.145, 0.231]</td>
    </tr>
    <tr>
      <th>O -&gt; F</th>
      <td>533</td>
      <td>210</td>
      <td>0.394</td>
      <td>[0.214, 0.581]</td>
    </tr>
    <tr>
      <th>O -&gt; M</th>
      <td>345</td>
      <td>151</td>
      <td>0.438</td>
      <td>[0.134, 0.659]</td>
    </tr>
    <tr>
      <th>O -&gt; O</th>
      <td>21</td>
      <td>9</td>
      <td>0.429</td>
      <td>[0.118, 0.731]</td>
    </tr>
  </tbody>
</table>
</div>




![png](h2_demographics_files/h2_demographics_9_1.png)



## 2a. Obliczenia (z cache)

**Co tu się dzieje:** jedna komórka liczy (albo wczytuje z `data/interim/h2/`) wszystko, co jest
niżej: macierze, modele GLMM i pooled, walidację. Pierwszy przebieg trwa kilkanaście minut (głównie
`lme4`), kolejne są natychmiastowe. Wynikiem jest słownik `R` z samymi agregatami.


```python
crude, adjusted = R["or_crude"], R["or_adjusted"]
main_res = pd.concat([crude, adjusted], ignore_index=True)
shown = main_res[
    [
        "controls",
        "sender_sex",
        "n",
        "n_senders",
        "p_right_same",
        "p_right_diff",
        "odds_ratio",
        "ci_low",
        "ci_high",
        "p_value",
    ]
].copy()
shown.columns = [
    "z kontrolami",
    "płeć nadawcy",
    "n swipe'ów",
    "n nadawców",
    "P(prawy | ta sama płeć)",
    "P(prawy | inna płeć)",
    "OR (pooled)",
    "OR dół 95%",
    "OR góra 95%",
    "p",
]
display(shown)

SEX_PL = {"F": "kobiety", "M": "mężczyźni", "O": "płeć O"}
colors = {"F": h2_figs.STYLE["purple"], "M": h2_figs.STYLE["blue"], "O": h2_figs.STYLE["gray"]}
h2_figs._apply()
plot = main_res.assign(
    label=lambda t: (
        t["sender_sex"].map(SEX_PL) + ", " + np.where(t["controls"], "z kontrolami", "surowy")
    )
).sort_values(["controls", "sender_sex"])
fig, ax = plt.subplots(figsize=(7, 3.2))
for y, (_, r) in enumerate(plot.iterrows()):
    h2_figs._dot(ax, y, r["odds_ratio"], r["ci_low"], r["ci_high"], colors[r["sender_sex"]])
ax.set_yticks(range(len(plot)), plot["label"])
ax.invert_yaxis()
h2_figs._or_axis(ax, 0.4, 4)
ax.set_xlabel("iloraz szans, ta sama vs inna płeć (pooled; skala log; 1 = brak związku)")
ax.set_title("Ta sama vs inna płeć, według płci nadawcy", loc="left")
plt.show()
```


<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>z kontrolami</th>
      <th>płeć nadawcy</th>
      <th>n swipe'ów</th>
      <th>n nadawców</th>
      <th>P(prawy | ta sama płeć)</th>
      <th>P(prawy | inna płeć)</th>
      <th>OR (pooled)</th>
      <th>OR dół 95%</th>
      <th>OR góra 95%</th>
      <th>p</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>0</th>
      <td>False</td>
      <td>F</td>
      <td>50301</td>
      <td>871</td>
      <td>0.200</td>
      <td>0.087</td>
      <td>2.645</td>
      <td>2.063</td>
      <td>3.390</td>
      <td>0.000</td>
    </tr>
    <tr>
      <th>1</th>
      <td>False</td>
      <td>M</td>
      <td>43095</td>
      <td>664</td>
      <td>0.199</td>
      <td>0.292</td>
      <td>0.602</td>
      <td>0.498</td>
      <td>0.729</td>
      <td>0.000</td>
    </tr>
    <tr>
      <th>2</th>
      <td>False</td>
      <td>O</td>
      <td>899</td>
      <td>30</td>
      <td>0.429</td>
      <td>0.411</td>
      <td>1.074</td>
      <td>0.490</td>
      <td>2.355</td>
      <td>0.858</td>
    </tr>
    <tr>
      <th>3</th>
      <td>True</td>
      <td>F</td>
      <td>50241</td>
      <td>871</td>
      <td>0.201</td>
      <td>0.087</td>
      <td>2.439</td>
      <td>1.909</td>
      <td>3.116</td>
      <td>0.000</td>
    </tr>
    <tr>
      <th>4</th>
      <td>True</td>
      <td>M</td>
      <td>42621</td>
      <td>659</td>
      <td>0.201</td>
      <td>0.295</td>
      <td>0.657</td>
      <td>0.541</td>
      <td>0.799</td>
      <td>0.000</td>
    </tr>
    <tr>
      <th>5</th>
      <td>True</td>
      <td>O</td>
      <td>855</td>
      <td>28</td>
      <td>0.450</td>
      <td>0.414</td>
      <td>1.143</td>
      <td>0.473</td>
      <td>2.759</td>
      <td>0.767</td>
    </tr>
  </tbody>
</table>
</div>




![png](h2_demographics_files/h2_demographics_11_1.png)



## 2a. Obliczenia (z cache)

**Co tu się dzieje:** jedna komórka liczy (albo wczytuje z `data/interim/h2/`) wszystko, co jest
niżej: macierze, modele GLMM i pooled, walidację. Pierwszy przebieg trwa kilkanaście minut (głównie
`lme4`), kolejne są natychmiastowe. Wynikiem jest słownik `R` z samymi agregatami.


```python
fig, axes = plt.subplots(1, 2, figsize=(9, 3.2))
perm_rows = []
for ax, g, col in zip(
    axes, ["F", "M"], [h2_figs.STYLE["purple"], h2_figs.STYLE["blue"]], strict=True
):
    obs, null = R["perm"][g]
    p = (np.sum(np.abs(null) >= abs(obs)) + 1) / (len(null) + 1)
    lo, hi = np.quantile(null, [0.025, 0.975])
    perm_rows.append(
        {
            "płeć nadawcy": g,
            "obserwowane log(OR)": obs,
            "przypadek 2,5%": lo,
            "przypadek 97,5%": hi,
            "p_perm": p,
        }
    )
    ax.hist(null, bins=30, color=h2_figs.STYLE["hair"], edgecolor="white")
    ax.axvline(obs, color=col, lw=2)
    ax.axvline(0, color=h2_figs.STYLE["gray"], ls="--", lw=1)
    ax.set_title(
        f"{SEX_PL[g]}: obserwowane log(OR) = {obs:.2f}, p = {p:.3f}", loc="left", fontsize=10
    )
    ax.set_xlabel("log(OR) ta sama vs inna płeć (szare = sam przypadek)")
axes[0].set_ylabel("liczba tasowań")
plt.tight_layout()
plt.show()
display(pd.DataFrame(perm_rows).set_index("płeć nadawcy"))
```



![png](h2_demographics_files/h2_demographics_13_0.png)




<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>obserwowane log(OR)</th>
      <th>przypadek 2,5%</th>
      <th>przypadek 97,5%</th>
      <th>p_perm</th>
    </tr>
    <tr>
      <th>płeć nadawcy</th>
      <th></th>
      <th></th>
      <th></th>
      <th></th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>F</th>
      <td>0.972</td>
      <td>-0.103</td>
      <td>0.109</td>
      <td>0.001</td>
    </tr>
    <tr>
      <th>M</th>
      <td>-0.507</td>
      <td>-0.066</td>
      <td>0.070</td>
      <td>0.001</td>
    </tr>
  </tbody>
</table>
</div>


### 4.1 Popularność profili czy premia za własną płeć? (Z1)

Powyższe OR mieszają dwie rzeczy: (i) profile kobiet mogą dostawać więcej prawych swipe'ów od wszystkich,
(ii) ludzie mogą mieć premię za własną płeć. Czy z tych danych da się je rozdzielić?

**Co jest zidentyfikowane.** W tabeli 2×2 (nadawca F/M × odbiorca F/M), z efektami nadawcy i odbiorcy,
istnieją dwie różnice „odbiorca F vs M": jedna dla nadawców F (luka `gap_F`) i jedna dla nadawców M
(`gap_M`). **Identyfikowany jest jeden kontrast interakcyjny** `2h = gap_F − gap_M`
(`sender_F × receiver_F`), a nie osobne premie za własną płeć dla kobiet i mężczyzn. Osobnych
`h_F`, `h_M` nie raportujemy.

**Założenie identyfikacyjne (potrzebne do rozdzielenia).** Popularność profili kobiet `π` jest taka sama
dla obu płci nadawców i premia za własną płeć `h` jest taka sama dla obu płci nadawców. Wtedy
`gap_F = π + h`, `gap_M = π − h`, więc `h = (gap_F + gap_M)/2 … ` w skali log-OR z odwróceniem znaku
dla mężczyzn, czyli `π` = współczynnik `receiver_F`, a `h` = współczynnik `sender_F × receiver_F`
(kodowanie nadawcy +1 dla kobiet, −1 dla mężczyzn). Jeśli założenie jest fałszywe (np. mężczyźni
inaczej oceniają popularność kobiet niż kobiety), `π` i `h` nie mają tej interpretacji. Zidentyfikowane
bez założeń zostają tylko `gap_F`, `gap_M` i ich iloraz `exp(2h)`.

`receiver_F` jest cechą odbiorcy skorelowaną z innymi cechami (wiek, miasto, sposób prowadzenia
profilu), więc „popularność profili kobiet" to nazwa zbiorcza, nie efekt samej płci. Płeć `O` jest
poza modelem (G16). Wnioski dotyczą zachowania uwarunkowanego ekspozycją (G1): korelacja, nie preferencja.


```python
sizes = R["sizes"]
print(
    f"próba Z1 bez kontroli: {sizes['z1_bare']} swipe'ów, z kontrolami (wiek, miasto): {sizes['z1_controls']}"  # noqa: E501
)
for tag, title in (("bare", "bez kontroli"), ("controls", "z kontrolami (wiek, miasto)")):
    d = R[f"z1_derived_{tag}"].copy()
    fit = R[f"z1_fit_{tag}"]
    src = fit["pm"].get("glmm_source")
    print(
        f"\n{title}: n = {fit['n']}, nadawców {fit['n_senders']}, odbiorców {fit['n_receivers']}; źródło GLMM: {src}"  # noqa: E501
    )
    d["OR [95% CI]"] = d.apply(
        lambda r: f"{r['or']:.2f} [{r['or_lo']:.2f}; {r['or_hi']:.2f}]", axis=1
    )
    display(
        d[["estimator", "quantity", "log_or", "se", "OR [95% CI]"]].set_index(
            ["estimator", "quantity"]
        )
    )
    g = fit["pm"].get("glmm")
    if fit["pm"]["glmm_ok"]:
        print(f"wariancja efektu nadawcy {g['var_sender']:.2f}, odbiorcy {g['var_receiver']:.2f}")
```

    próba Z1 bez kontroli: 91598 swipe'ów, z kontrolami (wiek, miasto): 91121

    bez kontroli: n = 91598, nadawców 1529, odbiorców 1343; źródło GLMM: lme4 (glmer, nAGQ=0)



<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th></th>
      <th>log_or</th>
      <th>se</th>
      <th>OR [95% CI]</th>
    </tr>
    <tr>
      <th>estimator</th>
      <th>quantity</th>
      <th></th>
      <th></th>
      <th></th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th rowspan="6" valign="top">pooled (populacyjne)</th>
      <th>pi: popularność profili F (przy symetrii)</th>
      <td>0.757</td>
      <td>0.084</td>
      <td>2.13 [1.81; 2.51]</td>
    </tr>
    <tr>
      <th>h: premia za własną płeć (przy symetrii)</th>
      <td>0.233</td>
      <td>0.080</td>
      <td>1.26 [1.08; 1.48]</td>
    </tr>
    <tr>
      <th>gap_F: odbiorca F vs M, nadawcy F</th>
      <td>0.990</td>
      <td>0.131</td>
      <td>2.69 [2.08; 3.48]</td>
    </tr>
    <tr>
      <th>gap_M: odbiorca F vs M, nadawcy M</th>
      <td>0.524</td>
      <td>0.099</td>
      <td>1.69 [1.39; 2.05]</td>
    </tr>
    <tr>
      <th>or_same_M: ta sama vs inna płeć, nadawcy M</th>
      <td>-0.524</td>
      <td>0.099</td>
      <td>0.59 [0.49; 0.72]</td>
    </tr>
    <tr>
      <th>ratio_of_gaps = 2h (bez założeń)</th>
      <td>0.466</td>
      <td>0.160</td>
      <td>1.59 [1.16; 2.18]</td>
    </tr>
    <tr>
      <th rowspan="6" valign="top">GLMM (warunkowe)</th>
      <th>pi: popularność profili F (przy symetrii)</th>
      <td>1.362</td>
      <td>0.060</td>
      <td>3.91 [3.47; 4.39]</td>
    </tr>
    <tr>
      <th>h: premia za własną płeć (przy symetrii)</th>
      <td>0.329</td>
      <td>0.028</td>
      <td>1.39 [1.32; 1.47]</td>
    </tr>
    <tr>
      <th>gap_F: odbiorca F vs M, nadawcy F</th>
      <td>1.692</td>
      <td>0.069</td>
      <td>5.43 [4.75; 6.21]</td>
    </tr>
    <tr>
      <th>gap_M: odbiorca F vs M, nadawcy M</th>
      <td>1.033</td>
      <td>0.064</td>
      <td>2.81 [2.48; 3.18]</td>
    </tr>
    <tr>
      <th>or_same_M: ta sama vs inna płeć, nadawcy M</th>
      <td>-1.033</td>
      <td>0.064</td>
      <td>0.36 [0.31; 0.40]</td>
    </tr>
    <tr>
      <th>ratio_of_gaps = 2h (bez założeń)</th>
      <td>0.659</td>
      <td>0.056</td>
      <td>1.93 [1.73; 2.16]</td>
    </tr>
  </tbody>
</table>
</div>


    wariancja efektu nadawcy 7.53, odbiorcy 0.70

    z kontrolami (wiek, miasto): n = 91121, nadawców 1524, odbiorców 1340; źródło GLMM: GPBoost



<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th></th>
      <th>log_or</th>
      <th>se</th>
      <th>OR [95% CI]</th>
    </tr>
    <tr>
      <th>estimator</th>
      <th>quantity</th>
      <th></th>
      <th></th>
      <th></th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th rowspan="6" valign="top">pooled (populacyjne)</th>
      <th>pi: popularność profili F (przy symetrii)</th>
      <td>0.649</td>
      <td>0.082</td>
      <td>1.91 [1.63; 2.25]</td>
    </tr>
    <tr>
      <th>h: premia za własną płeć (przy symetrii)</th>
      <td>0.227</td>
      <td>0.081</td>
      <td>1.25 [1.07; 1.47]</td>
    </tr>
    <tr>
      <th>gap_F: odbiorca F vs M, nadawcy F</th>
      <td>0.876</td>
      <td>0.128</td>
      <td>2.40 [1.87; 3.09]</td>
    </tr>
    <tr>
      <th>gap_M: odbiorca F vs M, nadawcy M</th>
      <td>0.422</td>
      <td>0.100</td>
      <td>1.53 [1.25; 1.86]</td>
    </tr>
    <tr>
      <th>or_same_M: ta sama vs inna płeć, nadawcy M</th>
      <td>-0.422</td>
      <td>0.100</td>
      <td>0.66 [0.54; 0.80]</td>
    </tr>
    <tr>
      <th>ratio_of_gaps = 2h (bez założeń)</th>
      <td>0.454</td>
      <td>0.162</td>
      <td>1.57 [1.15; 2.17]</td>
    </tr>
    <tr>
      <th rowspan="6" valign="top">GLMM (warunkowe)</th>
      <th>pi: popularność profili F (przy symetrii)</th>
      <td>1.224</td>
      <td>0.052</td>
      <td>3.40 [3.07; 3.77]</td>
    </tr>
    <tr>
      <th>h: premia za własną płeć (przy symetrii)</th>
      <td>0.326</td>
      <td>0.029</td>
      <td>1.39 [1.31; 1.47]</td>
    </tr>
    <tr>
      <th>gap_F: odbiorca F vs M, nadawcy F</th>
      <td>1.550</td>
      <td>0.064</td>
      <td>4.71 [4.16; 5.34]</td>
    </tr>
    <tr>
      <th>gap_M: odbiorca F vs M, nadawcy M</th>
      <td>0.895</td>
      <td>0.058</td>
      <td>2.45 [2.19; 2.74]</td>
    </tr>
    <tr>
      <th>or_same_M: ta sama vs inna płeć, nadawcy M</th>
      <td>-0.895</td>
      <td>0.058</td>
      <td>0.41 [0.36; 0.46]</td>
    </tr>
    <tr>
      <th>ratio_of_gaps = 2h (bez założeń)</th>
      <td>0.652</td>
      <td>0.057</td>
      <td>1.92 [1.72; 2.15]</td>
    </tr>
  </tbody>
</table>
</div>


    wariancja efektu nadawcy 7.86, odbiorcy 0.58



```python
fig = h2_figs.sex_decomposition(R, controls=False)
plt.show()
fig = h2_figs.sex_decomposition(R, controls=True)
plt.show()
```



![png](h2_demographics_files/h2_demographics_16_0.png)





![png](h2_demographics_files/h2_demographics_16_1.png)



**Model z efektami stałymi nadawcy (Z1 b).** Porównujemy, jak *ten sam nadawca* traktuje profile kobiet
i mężczyzn (efekty stałe nadawcy, SE klastrowane po odbiorcy). To najbardziej warunkowe OR ze
wszystkich, bo wyłącza całą różnorodność między nadawcami; pokazujemy je jako kontrolę kierunku, nie
jako główny wynik.


```python
rows = []
for tag, title in (("bare", "bez kontroli"), ("controls", "z kontrolami")):
    for variant, res in R[f"z1_fe_{tag}"].items():
        for nm, b, se in zip(res["names"], res["coef"], res["se"], strict=True):
            if nm.startswith("receiver_F") or nm.startswith("sender_F"):
                rows.append(
                    {
                        "model": title,
                        "wariant": variant,
                        "składnik": nm,
                        "log-OR": b,
                        "SE": se,
                        "OR [95% CI]": f"{np.exp(b):.2f} [{np.exp(b - 1.96 * se):.2f}; {np.exp(b + 1.96 * se):.2f}]",  # noqa: E501
                        "n": res["n_obs_used"],
                    }
                )
display(pd.DataFrame(rows).set_index(["model", "wariant", "składnik"]))
```


<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th></th>
      <th></th>
      <th>log-OR</th>
      <th>SE</th>
      <th>OR [95% CI]</th>
      <th>n</th>
    </tr>
    <tr>
      <th>model</th>
      <th>wariant</th>
      <th>składnik</th>
      <th></th>
      <th></th>
      <th></th>
      <th></th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th rowspan="3" valign="top">bez kontroli</th>
      <th>main_effect</th>
      <th>receiver_F</th>
      <td>1.159</td>
      <td>0.056</td>
      <td>3.19 [2.86; 3.55]</td>
      <td>74673</td>
    </tr>
    <tr>
      <th rowspan="2" valign="top">with_interaction</th>
      <th>receiver_F</th>
      <td>1.210</td>
      <td>0.058</td>
      <td>3.35 [3.00; 3.75]</td>
      <td>74673</td>
    </tr>
    <tr>
      <th>sender_F:receiver_F</th>
      <td>0.340</td>
      <td>0.033</td>
      <td>1.40 [1.32; 1.50]</td>
      <td>74673</td>
    </tr>
    <tr>
      <th rowspan="3" valign="top">z kontrolami</th>
      <th>main_effect</th>
      <th>receiver_F</th>
      <td>1.023</td>
      <td>0.053</td>
      <td>2.78 [2.51; 3.09]</td>
      <td>74322</td>
    </tr>
    <tr>
      <th rowspan="2" valign="top">with_interaction</th>
      <th>receiver_F</th>
      <td>1.073</td>
      <td>0.055</td>
      <td>2.92 [2.63; 3.25]</td>
      <td>74322</td>
    </tr>
    <tr>
      <th>sender_F:receiver_F</th>
      <td>0.329</td>
      <td>0.033</td>
      <td>1.39 [1.30; 1.48]</td>
      <td>74322</td>
    </tr>
  </tbody>
</table>
</div>


## 5. Wiek (Z2)

**Pytanie:** czy wiek nadawcy i odbiorcy wiąże się z prawym swipe'em, a jeśli tak, to jak? Używamy
tej samej specyfikacji co w H1: `same_band` (to samo pasmo), `age_band_diff_abs` (odległość w pasmach) i
`age_band_diff` (ze znakiem: pasmo odbiorcy − pasmo nadawcy; dla nadawców 18–20 nie bywa ujemna), plus
te same kontrole (para płci, miasto). Pasma: 18–20, 21–23, 24–26, 27+.

### 5.1 Macierz: odsetek prawych według wieku nadawcy i odbiorcy
Przedziały to bootstrap po nadawcach; komórki z mniej niż 5 nadawcami są ukryte (G12).


```python
m = R["z2_matrix"].copy()
m["odsetek [95% CI]"] = m.apply(
    lambda r: (
        "ukryte (< 5 nadawców)"
        if r["suppressed"]
        else f"{r['rate']:.3f} [{r['ci_low']:.3f}; {r['ci_high']:.3f}]"
    ),
    axis=1,
)
display(
    m[["sender_band", "receiver_band", "n", "n_senders", "odsetek [95% CI]"]].set_index(
        ["sender_band", "receiver_band"]
    )
)
fig = h2_figs.age_matrix(R)
plt.show()
```


<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th></th>
      <th>n</th>
      <th>n_senders</th>
      <th>odsetek [95% CI]</th>
    </tr>
    <tr>
      <th>sender_band</th>
      <th>receiver_band</th>
      <th></th>
      <th></th>
      <th></th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th rowspan="4" valign="top">18-20</th>
      <th>18-20</th>
      <td>39616</td>
      <td>892</td>
      <td>0.205 [0.179; 0.234]</td>
    </tr>
    <tr>
      <th>21-23</th>
      <td>11070</td>
      <td>809</td>
      <td>0.137 [0.112; 0.164]</td>
    </tr>
    <tr>
      <th>24-26</th>
      <td>4630</td>
      <td>677</td>
      <td>0.095 [0.073; 0.116]</td>
    </tr>
    <tr>
      <th>27+</th>
      <td>3137</td>
      <td>581</td>
      <td>0.066 [0.042; 0.097]</td>
    </tr>
    <tr>
      <th rowspan="4" valign="top">21-23</th>
      <th>18-20</th>
      <td>12819</td>
      <td>303</td>
      <td>0.263 [0.207; 0.326]</td>
    </tr>
    <tr>
      <th>21-23</th>
      <td>3981</td>
      <td>269</td>
      <td>0.271 [0.219; 0.328]</td>
    </tr>
    <tr>
      <th>24-26</th>
      <td>1767</td>
      <td>250</td>
      <td>0.205 [0.156; 0.256]</td>
    </tr>
    <tr>
      <th>27+</th>
      <td>1423</td>
      <td>213</td>
      <td>0.119 [0.074; 0.171]</td>
    </tr>
    <tr>
      <th rowspan="4" valign="top">24-26</th>
      <th>18-20</th>
      <td>4925</td>
      <td>125</td>
      <td>0.301 [0.186; 0.420]</td>
    </tr>
    <tr>
      <th>21-23</th>
      <td>1763</td>
      <td>125</td>
      <td>0.313 [0.205; 0.425]</td>
    </tr>
    <tr>
      <th>24-26</th>
      <td>811</td>
      <td>115</td>
      <td>0.270 [0.180; 0.363]</td>
    </tr>
    <tr>
      <th>27+</th>
      <td>716</td>
      <td>100</td>
      <td>0.175 [0.088; 0.285]</td>
    </tr>
    <tr>
      <th rowspan="4" valign="top">27+</th>
      <th>18-20</th>
      <td>4118</td>
      <td>135</td>
      <td>0.242 [0.175; 0.326]</td>
    </tr>
    <tr>
      <th>21-23</th>
      <td>1399</td>
      <td>135</td>
      <td>0.215 [0.155; 0.287]</td>
    </tr>
    <tr>
      <th>24-26</th>
      <td>741</td>
      <td>124</td>
      <td>0.236 [0.168; 0.313]</td>
    </tr>
    <tr>
      <th>27+</th>
      <td>801</td>
      <td>107</td>
      <td>0.253 [0.176; 0.339]</td>
    </tr>
  </tbody>
</table>
</div>




![png](h2_demographics_files/h2_demographics_20_1.png)



### 5.2 Model i OR składników

Dwie parametryzacje **tego samego modelu** (ten sam log-likelihood): `linear` (jak w H1: `same_band`,
`age_band_diff_abs`, `age_band_diff`) oraz `dir`, która wprost podaje OR starszego i młodszego odbiorcy
**na jedno pasmo różnicy**. `fe=1` dodaje efekty stałe pasma nadawcy (wrażliwość). Dla każdego OR
podany jest estymator.


```python
z2 = R["z2_models"]
rows = []
for key, est in z2.items():
    if key == "n":
        continue
    t = h2_audit.term_table(est, key)
    t = t[
        t["term"].isin(
            [
                "same_band",
                "age_band_diff_abs",
                "age_band_diff",
                "older_per_band",
                "younger_per_band",
            ]
        )
    ]
    rows.append(t)
t2 = pd.concat(rows)
t2["OR [95% CI]"] = t2.apply(
    lambda r: (
        f"{r['or']:.2f} [{r['or_lo']:.2f}; {r['or_hi']:.2f}]"
        if np.isfinite(r["or_lo"])
        else f"{r['or']:.2f} (bez SE)"
    ),
    axis=1,
)
t2["parametryzacja | FE pasma"] = t2["model"]
display(
    t2.set_index(["parametryzacja | FE pasma", "term", "estimator"])[["coef", "se", "OR [95% CI]"]]
)
print(
    "n próby wiekowej:",
    z2["n"],
    "| źródło GLMM:",
    {k: v.get("glmm_source") for k, v in z2.items() if k != "n"},
)
ll = {k: (v["pooled"]["loglik"]) for k, v in z2.items() if k != "n"}
print(
    "log-likelihood (pooled): linear vs dir równe:",
    np.isclose(ll["linear|fe=0"], ll["dir|fe=0"], atol=1e-6),
    np.isclose(ll["linear|fe=1"], ll["dir|fe=1"], atol=1e-6),
)
fig = h2_figs.age_or(R)
plt.show()
```


<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th></th>
      <th></th>
      <th>coef</th>
      <th>se</th>
      <th>OR [95% CI]</th>
    </tr>
    <tr>
      <th>parametryzacja | FE pasma</th>
      <th>term</th>
      <th>estimator</th>
      <th></th>
      <th></th>
      <th></th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th rowspan="6" valign="top">linear|fe=0</th>
      <th>same_band</th>
      <th>pooled (populacyjne)</th>
      <td>-0.259</td>
      <td>0.163</td>
      <td>0.77 [0.56; 1.06]</td>
    </tr>
    <tr>
      <th>age_band_diff_abs</th>
      <th>pooled (populacyjne)</th>
      <td>-0.300</td>
      <td>0.092</td>
      <td>0.74 [0.62; 0.89]</td>
    </tr>
    <tr>
      <th>age_band_diff</th>
      <th>pooled (populacyjne)</th>
      <td>-0.241</td>
      <td>0.045</td>
      <td>0.79 [0.72; 0.86]</td>
    </tr>
    <tr>
      <th>same_band</th>
      <th>GLMM (warunkowe)</th>
      <td>0.001</td>
      <td>0.057</td>
      <td>1.00 [0.90; 1.12]</td>
    </tr>
    <tr>
      <th>age_band_diff_abs</th>
      <th>GLMM (warunkowe)</th>
      <td>-0.395</td>
      <td>0.034</td>
      <td>0.67 [0.63; 0.72]</td>
    </tr>
    <tr>
      <th>age_band_diff</th>
      <th>GLMM (warunkowe)</th>
      <td>-0.334</td>
      <td>0.029</td>
      <td>0.72 [0.68; 0.76]</td>
    </tr>
    <tr>
      <th rowspan="6" valign="top">dir|fe=0</th>
      <th>same_band</th>
      <th>pooled (populacyjne)</th>
      <td>-0.259</td>
      <td>0.163</td>
      <td>0.77 [0.56; 1.06]</td>
    </tr>
    <tr>
      <th>older_per_band</th>
      <th>pooled (populacyjne)</th>
      <td>-0.541</td>
      <td>0.110</td>
      <td>0.58 [0.47; 0.72]</td>
    </tr>
    <tr>
      <th>younger_per_band</th>
      <th>pooled (populacyjne)</th>
      <td>-0.059</td>
      <td>0.094</td>
      <td>0.94 [0.78; 1.13]</td>
    </tr>
    <tr>
      <th>same_band</th>
      <th>GLMM (warunkowe)</th>
      <td>0.001</td>
      <td>0.057</td>
      <td>1.00 [0.90; 1.12]</td>
    </tr>
    <tr>
      <th>older_per_band</th>
      <th>GLMM (warunkowe)</th>
      <td>-0.729</td>
      <td>0.045</td>
      <td>0.48 [0.44; 0.53]</td>
    </tr>
    <tr>
      <th>younger_per_band</th>
      <th>GLMM (warunkowe)</th>
      <td>-0.061</td>
      <td>0.044</td>
      <td>0.94 [0.86; 1.03]</td>
    </tr>
    <tr>
      <th rowspan="6" valign="top">linear|fe=1</th>
      <th>same_band</th>
      <th>pooled (populacyjne)</th>
      <td>0.030</td>
      <td>0.066</td>
      <td>1.03 [0.90; 1.17]</td>
    </tr>
    <tr>
      <th>age_band_diff_abs</th>
      <th>pooled (populacyjne)</th>
      <td>-0.209</td>
      <td>0.051</td>
      <td>0.81 [0.73; 0.90]</td>
    </tr>
    <tr>
      <th>age_band_diff</th>
      <th>pooled (populacyjne)</th>
      <td>-0.167</td>
      <td>0.030</td>
      <td>0.85 [0.80; 0.90]</td>
    </tr>
    <tr>
      <th>same_band</th>
      <th>GLMM (warunkowe)</th>
      <td>-0.004</td>
      <td>0.057</td>
      <td>1.00 [0.89; 1.11]</td>
    </tr>
    <tr>
      <th>age_band_diff_abs</th>
      <th>GLMM (warunkowe)</th>
      <td>-0.401</td>
      <td>0.034</td>
      <td>0.67 [0.63; 0.72]</td>
    </tr>
    <tr>
      <th>age_band_diff</th>
      <th>GLMM (warunkowe)</th>
      <td>-0.321</td>
      <td>0.031</td>
      <td>0.73 [0.68; 0.77]</td>
    </tr>
    <tr>
      <th rowspan="6" valign="top">dir|fe=1</th>
      <th>same_band</th>
      <th>pooled (populacyjne)</th>
      <td>0.030</td>
      <td>0.066</td>
      <td>1.03 [0.90; 1.17]</td>
    </tr>
    <tr>
      <th>older_per_band</th>
      <th>pooled (populacyjne)</th>
      <td>-0.377</td>
      <td>0.061</td>
      <td>0.69 [0.61; 0.77]</td>
    </tr>
    <tr>
      <th>younger_per_band</th>
      <th>pooled (populacyjne)</th>
      <td>-0.042</td>
      <td>0.057</td>
      <td>0.96 [0.86; 1.07]</td>
    </tr>
    <tr>
      <th>same_band</th>
      <th>GLMM (warunkowe)</th>
      <td>-0.004</td>
      <td>0.057</td>
      <td>1.00 [0.89; 1.11]</td>
    </tr>
    <tr>
      <th>older_per_band</th>
      <th>GLMM (warunkowe)</th>
      <td>-0.722</td>
      <td>0.046</td>
      <td>0.49 [0.44; 0.53]</td>
    </tr>
    <tr>
      <th>younger_per_band</th>
      <th>GLMM (warunkowe)</th>
      <td>-0.080</td>
      <td>0.046</td>
      <td>0.92 [0.84; 1.01]</td>
    </tr>
  </tbody>
</table>
</div>


    n próby wiekowej: 93717 | źródło GLMM: {'linear|fe=0': 'lme4 (glmer, nAGQ=0)', 'dir|fe=0': 'lme4 (glmer, nAGQ=0)', 'linear|fe=1': 'lme4 (glmer, nAGQ=0)', 'dir|fe=1': 'lme4 (glmer, nAGQ=0)'}
    log-likelihood (pooled): linear vs dir równe: True True




![png](h2_demographics_files/h2_demographics_22_2.png)



### 5.3 Spójność z H1: skąd różnice w OR wieku

H1 (v1) podaje OR starszego o 1 pasmo ≈ 0,62 [0,57; 0,68], o 2+ ≈ 0,35 [0,29; 0,43], młodszego o 1 ≈ 0,97
[0,87; 1,09]: model z dummies dla różnicy pasm, efektami stałymi pasma nadawcy, **bez kontroli płci i
miasta**, SE klastrowane po nadawcy, próba 92 754 swipe'ów (wymaga znanego pola stylu życia). Poniżej
zmieniamy jedną rzecz naraz (`age_direction_check` z `rentfriends.h1_audit`, tylko do odczytu).


```python
if "z2_bridge" in R:
    b = R["z2_bridge"].copy()
    b["OR [95% CI]"] = b.apply(
        lambda r: f"{r['or']:.2f} [{r['or_lo']:.2f}; {r['or_hi']:.2f}]", axis=1
    )
    display(
        b.pivot(index="step", columns="term", values="OR [95% CI]")[
            ["younger_by_2plus", "younger_by_1", "older_by_1", "older_by_2plus"]
        ]
    )
    print(b.groupby("step")["n"].first().to_frame("n swipe'ów"))
    fig = h2_figs.bridge(R)
    plt.show()
else:
    print("Brak pliku h1_analysis_dataset_v1.parquet: pomijam porównanie z H1.")
```


<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th>term</th>
      <th>younger_by_2plus</th>
      <th>younger_by_1</th>
      <th>older_by_1</th>
      <th>older_by_2plus</th>
    </tr>
    <tr>
      <th>step</th>
      <th></th>
      <th></th>
      <th></th>
      <th></th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>1. próba H1 (92 754), SE po nadawcy</th>
      <td>0.99 [0.81; 1.20]</td>
      <td>0.97 [0.87; 1.09]</td>
      <td>0.62 [0.56; 0.68]</td>
      <td>0.36 [0.29; 0.43]</td>
    </tr>
    <tr>
      <th>2. próba H2 (93 717), SE po nadawcy</th>
      <td>1.00 [0.82; 1.21]</td>
      <td>0.97 [0.87; 1.09]</td>
      <td>0.62 [0.57; 0.68]</td>
      <td>0.35 [0.29; 0.43]</td>
    </tr>
    <tr>
      <th>3. + klastry nadawca i odbiorca</th>
      <td>1.00 [0.80; 1.24]</td>
      <td>0.97 [0.86; 1.10]</td>
      <td>0.62 [0.55; 0.70]</td>
      <td>0.35 [0.29; 0.44]</td>
    </tr>
    <tr>
      <th>4. + kontrole: para płci, miasto</th>
      <td>0.87 [0.70; 1.07]</td>
      <td>0.92 [0.82; 1.04]</td>
      <td>0.67 [0.59; 0.74]</td>
      <td>0.41 [0.33; 0.50]</td>
    </tr>
  </tbody>
</table>
</div>


                                         n swipe'ów
    step
    1. próba H1 (92 754), SE po nadawcy       92754
    2. próba H2 (93 717), SE po nadawcy       93717
    3. + klastry nadawca i odbiorca           93717
    4. + kontrole: para płci, miasto          93717




![png](h2_demographics_files/h2_demographics_24_2.png)



## 6. Estymatory, wrażliwość i walidacja

### 6.1 Estymator populacyjny vs warunkowy (Z3)

Tabela obok siebie dla modeli z sekcji 4.1 i 5.2. **Różnica jest duża**, bo efekt nadawcy ma wariancję
ok. 7,9 (SD ok. 2,8 logitu): dla konkretnego nadawcy prawy swipe jest albo prawie pewny, albo prawie
wykluczony, więc OR warunkowe (na tego samego nadawcę i odbiorcę) są dalej od 1 niż OR populacyjne
(uśrednione po ludziach). Nie wolno ich porównywać z OR z innego estymatora bez tego zastrzeżenia.


```python
rows = []


def add(model, est, terms):
    t = h2_audit.term_table(est, model, terms)
    for term in terms:
        r = {"model": model, "składnik": term}
        for _, x in t[t["term"] == term].iterrows():
            key = "pooled" if x["estimator"].startswith("pooled") else "GLMM"
            r[f"OR {key} [95% CI]"] = (
                f"{x['or']:.2f} [{x['or_lo']:.2f}; {x['or_hi']:.2f}]"
                if np.isfinite(x["or_lo"])
                else f"{x['or']:.2f} (bez SE)"
            )
        r["źródło GLMM"] = est.get("glmm_source")
        r["wariancja nadawcy / odbiorcy"] = (
            f"{est['glmm']['var_sender']:.1f} / {est['glmm']['var_receiver']:.1f}"
            if est.get("glmm") and "var_sender" in est["glmm"]
            else ""
        )
        rows.append(r)


for tag, title in (("bare", "Z1 bez kontroli"), ("controls", "Z1 z kontrolami")):
    add(title, R[f"z1_fit_{tag}"]["pm"], ["receiver_F", "sender_F:receiver_F"])
for key in ("linear|fe=0", "linear|fe=1", "dir|fe=0", "dir|fe=1"):
    terms = (
        ["same_band", "age_band_diff_abs", "age_band_diff"]
        if key.startswith("linear")
        else ["older_per_band", "younger_per_band"]
    )
    add(f"Z2 {key}", z2[key], terms)
cmp_tbl = pd.DataFrame(rows).set_index(["model", "składnik"])
display(cmp_tbl)
fig = h2_figs.estimators(R)
plt.show()
```


<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th></th>
      <th>OR pooled [95% CI]</th>
      <th>OR GLMM [95% CI]</th>
      <th>źródło GLMM</th>
      <th>wariancja nadawcy / odbiorcy</th>
    </tr>
    <tr>
      <th>model</th>
      <th>składnik</th>
      <th></th>
      <th></th>
      <th></th>
      <th></th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th rowspan="2" valign="top">Z1 bez kontroli</th>
      <th>receiver_F</th>
      <td>2.13 [1.81; 2.51]</td>
      <td>3.91 [3.47; 4.39]</td>
      <td>lme4 (glmer, nAGQ=0)</td>
      <td>7.5 / 0.7</td>
    </tr>
    <tr>
      <th>sender_F:receiver_F</th>
      <td>1.26 [1.08; 1.48]</td>
      <td>1.39 [1.32; 1.47]</td>
      <td>lme4 (glmer, nAGQ=0)</td>
      <td>7.5 / 0.7</td>
    </tr>
    <tr>
      <th rowspan="2" valign="top">Z1 z kontrolami</th>
      <th>receiver_F</th>
      <td>1.91 [1.63; 2.25]</td>
      <td>3.40 [3.07; 3.77]</td>
      <td>GPBoost</td>
      <td>7.9 / 0.6</td>
    </tr>
    <tr>
      <th>sender_F:receiver_F</th>
      <td>1.25 [1.07; 1.47]</td>
      <td>1.39 [1.31; 1.47]</td>
      <td>GPBoost</td>
      <td>7.9 / 0.6</td>
    </tr>
    <tr>
      <th rowspan="3" valign="top">Z2 linear|fe=0</th>
      <th>same_band</th>
      <td>0.77 [0.56; 1.06]</td>
      <td>1.00 [0.90; 1.12]</td>
      <td>lme4 (glmer, nAGQ=0)</td>
      <td>7.5 / 0.6</td>
    </tr>
    <tr>
      <th>age_band_diff_abs</th>
      <td>0.74 [0.62; 0.89]</td>
      <td>0.67 [0.63; 0.72]</td>
      <td>lme4 (glmer, nAGQ=0)</td>
      <td>7.5 / 0.6</td>
    </tr>
    <tr>
      <th>age_band_diff</th>
      <td>0.79 [0.72; 0.86]</td>
      <td>0.72 [0.68; 0.76]</td>
      <td>lme4 (glmer, nAGQ=0)</td>
      <td>7.5 / 0.6</td>
    </tr>
    <tr>
      <th rowspan="3" valign="top">Z2 linear|fe=1</th>
      <th>same_band</th>
      <td>1.03 [0.90; 1.17]</td>
      <td>1.00 [0.89; 1.11]</td>
      <td>lme4 (glmer, nAGQ=0)</td>
      <td>7.5 / 0.6</td>
    </tr>
    <tr>
      <th>age_band_diff_abs</th>
      <td>0.81 [0.73; 0.90]</td>
      <td>0.67 [0.63; 0.72]</td>
      <td>lme4 (glmer, nAGQ=0)</td>
      <td>7.5 / 0.6</td>
    </tr>
    <tr>
      <th>age_band_diff</th>
      <td>0.85 [0.80; 0.90]</td>
      <td>0.73 [0.68; 0.77]</td>
      <td>lme4 (glmer, nAGQ=0)</td>
      <td>7.5 / 0.6</td>
    </tr>
    <tr>
      <th rowspan="2" valign="top">Z2 dir|fe=0</th>
      <th>older_per_band</th>
      <td>0.58 [0.47; 0.72]</td>
      <td>0.48 [0.44; 0.53]</td>
      <td>lme4 (glmer, nAGQ=0)</td>
      <td>7.5 / 0.6</td>
    </tr>
    <tr>
      <th>younger_per_band</th>
      <td>0.94 [0.78; 1.13]</td>
      <td>0.94 [0.86; 1.03]</td>
      <td>lme4 (glmer, nAGQ=0)</td>
      <td>7.5 / 0.6</td>
    </tr>
    <tr>
      <th rowspan="2" valign="top">Z2 dir|fe=1</th>
      <th>older_per_band</th>
      <td>0.69 [0.61; 0.77]</td>
      <td>0.49 [0.44; 0.53]</td>
      <td>lme4 (glmer, nAGQ=0)</td>
      <td>7.5 / 0.6</td>
    </tr>
    <tr>
      <th>younger_per_band</th>
      <td>0.96 [0.86; 1.07]</td>
      <td>0.92 [0.84; 1.01]</td>
      <td>lme4 (glmer, nAGQ=0)</td>
      <td>7.5 / 0.6</td>
    </tr>
  </tbody>
</table>
</div>




![png](h2_demographics_files/h2_demographics_26_1.png)



## 3. Macierz: jaki odsetek swipe'ów jest prawy, według płci nadawcy i odbiorcy

**Jak czytać:** wiersz to płeć nadawcy, kolumna to płeć odbiorcy. Komórka `F → M` to odsetek prawych
swipe'ów, które **kobiety** dały **mężczyznom**. Jeśli ludzie wolą swoją płeć, przekątna (`F → F`,
`M → M`) będzie ciemniejsza niż reszta.

Przedziały ufności w tabeli (`ci`) liczymy przez **bootstrap po nadawcach**: losujemy całych ludzi, a nie
pojedyncze swipe'y. Są szersze niż przedział Wilsona z EDA, który zakładał, że każdy swipe jest niezależny.

Płeć `O` jest rzadka i najczęściej powstaje przez zmianę płci w profilu (G16), więc te komórki czytamy
ostrożnie. Tę macierz widzieliśmy przed H2, dlatego jest eksploracyjna.


```python
sens = R["sensitivity"]
sens_shown = sens[
    ["scenario", "sender_sex", "scenario_swipes", "n", "odds_ratio", "ci_low", "ci_high"]
].copy()
sens_shown.columns = [
    "wariant",
    "płeć nadawcy",
    "swipe'y w wariancie",
    "swipe'y tej płci",
    "OR (pooled)",
    "OR dół 95%",
    "OR góra 95%",
]
display(sens_shown.set_index(["wariant", "płeć nadawcy"]))
h2_figs._apply()
fig, axes = plt.subplots(1, 2, figsize=(10, 3.4), sharex=True)
for ax, g in zip(axes, ["F", "M"], strict=True):
    part = sens[sens["sender_sex"] == g].reset_index(drop=True)
    for y, (_, r) in enumerate(part.iterrows()):
        h2_figs._dot(ax, y, r["odds_ratio"], r["ci_low"], r["ci_high"], colors[g])
    ax.set_yticks(range(len(part)), part["scenario"] if g == "F" else [])
    ax.invert_yaxis()
    h2_figs._or_axis(ax, 0.4, 4)
    ax.set_title(f"nadawcy: {SEX_PL[g]}", loc="left")
    ax.set_xlabel("iloraz szans (pooled; skala log)")
plt.tight_layout()
plt.show()
```


<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th></th>
      <th>swipe'y w wariancie</th>
      <th>swipe'y tej płci</th>
      <th>OR (pooled)</th>
      <th>OR dół 95%</th>
      <th>OR góra 95%</th>
    </tr>
    <tr>
      <th>wariant</th>
      <th>płeć nadawcy</th>
      <th></th>
      <th></th>
      <th></th>
      <th></th>
      <th></th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th rowspan="3" valign="top">main (as-of, no Hyderabad)</th>
      <th>F</th>
      <td>94295</td>
      <td>50301</td>
      <td>2.645</td>
      <td>2.063</td>
      <td>3.390</td>
    </tr>
    <tr>
      <th>M</th>
      <td>94295</td>
      <td>43095</td>
      <td>0.602</td>
      <td>0.498</td>
      <td>0.729</td>
    </tr>
    <tr>
      <th>O</th>
      <td>94295</td>
      <td>899</td>
      <td>1.074</td>
      <td>0.490</td>
      <td>2.355</td>
    </tr>
    <tr>
      <th rowspan="3" valign="top">current profile (users table)</th>
      <th>F</th>
      <td>94295</td>
      <td>48765</td>
      <td>2.514</td>
      <td>1.968</td>
      <td>3.212</td>
    </tr>
    <tr>
      <th>M</th>
      <td>94295</td>
      <td>41838</td>
      <td>0.603</td>
      <td>0.496</td>
      <td>0.733</td>
    </tr>
    <tr>
      <th>O</th>
      <td>94295</td>
      <td>3692</td>
      <td>1.017</td>
      <td>0.733</td>
      <td>1.410</td>
    </tr>
    <tr>
      <th rowspan="3" valign="top">only prior_version swipes</th>
      <th>F</th>
      <td>47465</td>
      <td>24791</td>
      <td>2.280</td>
      <td>1.684</td>
      <td>3.087</td>
    </tr>
    <tr>
      <th>M</th>
      <td>47465</td>
      <td>22121</td>
      <td>0.524</td>
      <td>0.402</td>
      <td>0.681</td>
    </tr>
    <tr>
      <th>O</th>
      <td>47465</td>
      <td>553</td>
      <td>1.446</td>
      <td>0.518</td>
      <td>4.036</td>
    </tr>
    <tr>
      <th rowspan="3" valign="top">with Hyderabad</th>
      <th>F</th>
      <td>95144</td>
      <td>50313</td>
      <td>2.641</td>
      <td>2.062</td>
      <td>3.384</td>
    </tr>
    <tr>
      <th>M</th>
      <td>95144</td>
      <td>43932</td>
      <td>0.598</td>
      <td>0.495</td>
      <td>0.722</td>
    </tr>
    <tr>
      <th>O</th>
      <td>95144</td>
      <td>899</td>
      <td>1.074</td>
      <td>0.490</td>
      <td>2.355</td>
    </tr>
    <tr>
      <th rowspan="3" valign="top">without extreme senders (G10)</th>
      <th>F</th>
      <td>78327</td>
      <td>41977</td>
      <td>2.839</td>
      <td>2.184</td>
      <td>3.692</td>
    </tr>
    <tr>
      <th>M</th>
      <td>78327</td>
      <td>35597</td>
      <td>0.559</td>
      <td>0.454</td>
      <td>0.687</td>
    </tr>
    <tr>
      <th>O</th>
      <td>78327</td>
      <td>753</td>
      <td>1.036</td>
      <td>0.420</td>
      <td>2.556</td>
    </tr>
    <tr>
      <th rowspan="3" valign="top">senders with &gt;= 10 swipes</th>
      <th>F</th>
      <td>92587</td>
      <td>49325</td>
      <td>2.643</td>
      <td>2.053</td>
      <td>3.402</td>
    </tr>
    <tr>
      <th>M</th>
      <td>92587</td>
      <td>42387</td>
      <td>0.598</td>
      <td>0.493</td>
      <td>0.725</td>
    </tr>
    <tr>
      <th>O</th>
      <td>92587</td>
      <td>875</td>
      <td>1.421</td>
      <td>0.698</td>
      <td>2.892</td>
    </tr>
  </tbody>
</table>
</div>




![png](h2_demographics_files/h2_demographics_28_1.png)



### 6.3 Czy cechy demograficzne pomagają przewidywać swipe'y u nowych osób? (Z4)

**Jak sprawdzamy:** dzielimy ludzi na 5 grup. Uczymy model na 4, testujemy na piątej, 5 razy.
Robimy to **dwa razy**: z grupami po **nadawcach** (nowy nadawca) i po **odbiorcach** (nowy odbiorca).
Modele: `null` (stały odsetek), `sex` (para płci), `sex+age` (dodatkowo `age_band_diff`, `same_band`,
jak przed audytem), `sex+age3` (jak w H1: dodatkowo `age_band_diff_abs`).

**Jak czytać:** zbiorcze metryki out-of-fold i **sparowane różnice** z przedziałem z bootstrapu po
nadawcach (ten sam resampling dla obu modeli). `log loss`: mniejszy = lepiej. `AUC` 0,5 = zgadywanie.
`AUC-PR` porównujemy z odsetkiem prawych (null). Rozrzut między foldami pokazujemy osobno.


```python
for g, title in (("sender", "foldy po nadawcach"), ("receiver", "foldy po odbiorcach")):
    cv = R[f"z4_cv_{g}"]
    print(f"== {title} (n = {cv['n']}, bootstrap {cv['n_boot']}) ==")
    mt = cv["metrics"].copy()
    mt["wartość [95% CI]"] = mt.apply(
        lambda r: f"{r['value']:.4f} [{r['ci_low']:.4f}; {r['ci_high']:.4f}]", axis=1
    )
    display(
        mt.pivot(index="block", columns="metric", values="wartość [95% CI]").loc[
            ["null", "sex", "sex+age", "sex+age3"]
        ]
    )
    de = cv["deltas"].copy()
    de["Δ [95% CI]"] = de.apply(
        lambda r: f"{r['delta']:+.4f} [{r['ci_low']:+.4f}; {r['ci_high']:+.4f}]", axis=1
    )
    display(de.pivot(index="comparison", columns="metric", values="Δ [95% CI]"))
    pf = cv["per_fold"]
    display(
        pf.groupby("block")[["logloss", "auc", "auc_pr"]]
        .agg(["mean", "std"])
        .loc[["null", "sex", "sex+age", "sex+age3"]]
    )
fig = h2_figs.cv_deltas(R)
plt.show()
```

    == foldy po nadawcach (n = 93717, bootstrap 1000) ==



<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th>metric</th>
      <th>auc</th>
      <th>auc_pr</th>
      <th>logloss</th>
    </tr>
    <tr>
      <th>block</th>
      <th></th>
      <th></th>
      <th></th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>null</th>
      <td>0.5000 [0.5000; 0.5000]</td>
      <td>0.2062 [0.1839; 0.2306]</td>
      <td>0.5089 [0.4788; 0.5417]</td>
    </tr>
    <tr>
      <th>sex</th>
      <td>0.5941 [0.5649; 0.6239]</td>
      <td>0.2527 [0.2214; 0.2909]</td>
      <td>0.4946 [0.4651; 0.5263]</td>
    </tr>
    <tr>
      <th>sex+age</th>
      <td>0.6195 [0.5900; 0.6492]</td>
      <td>0.2753 [0.2406; 0.3189]</td>
      <td>0.4912 [0.4613; 0.5228]</td>
    </tr>
    <tr>
      <th>sex+age3</th>
      <td>0.6288 [0.5968; 0.6587]</td>
      <td>0.2858 [0.2485; 0.3304]</td>
      <td>0.4901 [0.4603; 0.5209]</td>
    </tr>
  </tbody>
</table>
</div>



<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th>metric</th>
      <th>auc</th>
      <th>auc_pr</th>
      <th>logloss</th>
    </tr>
    <tr>
      <th>comparison</th>
      <th></th>
      <th></th>
      <th></th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>sex vs null</th>
      <td>+0.0941 [+0.0649; +0.1239]</td>
      <td>+0.0465 [+0.0286; +0.0689]</td>
      <td>-0.0143 [-0.0221; -0.0065]</td>
    </tr>
    <tr>
      <th>sex+age vs sex</th>
      <td>+0.0254 [+0.0118; +0.0410]</td>
      <td>+0.0226 [+0.0117; +0.0371]</td>
      <td>-0.0034 [-0.0066; -0.0003]</td>
    </tr>
    <tr>
      <th>sex+age3 vs null</th>
      <td>+0.1288 [+0.0968; +0.1587]</td>
      <td>+0.0796 [+0.0541; +0.1098]</td>
      <td>-0.0188 [-0.0284; -0.0086]</td>
    </tr>
    <tr>
      <th>sex+age3 vs sex</th>
      <td>+0.0347 [+0.0175; +0.0525]</td>
      <td>+0.0331 [+0.0202; +0.0475]</td>
      <td>-0.0045 [-0.0078; -0.0010]</td>
    </tr>
  </tbody>
</table>
</div>



<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead tr th {
        text-align: left;
    }

    .dataframe thead tr:last-of-type th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr>
      <th></th>
      <th colspan="2" halign="left">logloss</th>
      <th colspan="2" halign="left">auc</th>
      <th colspan="2" halign="left">auc_pr</th>
    </tr>
    <tr>
      <th></th>
      <th>mean</th>
      <th>std</th>
      <th>mean</th>
      <th>std</th>
      <th>mean</th>
      <th>std</th>
    </tr>
    <tr>
      <th>block</th>
      <th></th>
      <th></th>
      <th></th>
      <th></th>
      <th></th>
      <th></th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>null</th>
      <td>0.506</td>
      <td>0.051</td>
      <td>0.500</td>
      <td>0.000</td>
      <td>0.204</td>
      <td>0.038</td>
    </tr>
    <tr>
      <th>sex</th>
      <td>0.492</td>
      <td>0.041</td>
      <td>0.603</td>
      <td>0.038</td>
      <td>0.259</td>
      <td>0.065</td>
    </tr>
    <tr>
      <th>sex+age</th>
      <td>0.489</td>
      <td>0.038</td>
      <td>0.620</td>
      <td>0.038</td>
      <td>0.281</td>
      <td>0.067</td>
    </tr>
    <tr>
      <th>sex+age3</th>
      <td>0.488</td>
      <td>0.038</td>
      <td>0.630</td>
      <td>0.046</td>
      <td>0.296</td>
      <td>0.077</td>
    </tr>
  </tbody>
</table>
</div>


    == foldy po odbiorcach (n = 93717, bootstrap 1000) ==



<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th>metric</th>
      <th>auc</th>
      <th>auc_pr</th>
      <th>logloss</th>
    </tr>
    <tr>
      <th>block</th>
      <th></th>
      <th></th>
      <th></th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>null</th>
      <td>0.5000 [0.5000; 0.5000]</td>
      <td>0.2062 [0.1839; 0.2306]</td>
      <td>0.5089 [0.4788; 0.5417]</td>
    </tr>
    <tr>
      <th>sex</th>
      <td>0.6128 [0.5880; 0.6401]</td>
      <td>0.2712 [0.2349; 0.3105]</td>
      <td>0.4914 [0.4623; 0.5224]</td>
    </tr>
    <tr>
      <th>sex+age</th>
      <td>0.6382 [0.6072; 0.6705]</td>
      <td>0.3031 [0.2588; 0.3582]</td>
      <td>0.4870 [0.4581; 0.5175]</td>
    </tr>
    <tr>
      <th>sex+age3</th>
      <td>0.6420 [0.6104; 0.6734]</td>
      <td>0.3126 [0.2648; 0.3657]</td>
      <td>0.4856 [0.4573; 0.5155]</td>
    </tr>
  </tbody>
</table>
</div>



<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th>metric</th>
      <th>auc</th>
      <th>auc_pr</th>
      <th>logloss</th>
    </tr>
    <tr>
      <th>comparison</th>
      <th></th>
      <th></th>
      <th></th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>sex vs null</th>
      <td>+0.1128 [+0.0880; +0.1401]</td>
      <td>+0.0650 [+0.0438; +0.0919]</td>
      <td>-0.0175 [-0.0259; -0.0097]</td>
    </tr>
    <tr>
      <th>sex+age vs sex</th>
      <td>+0.0254 [+0.0123; +0.0380]</td>
      <td>+0.0319 [+0.0145; +0.0545]</td>
      <td>-0.0044 [-0.0078; -0.0012]</td>
    </tr>
    <tr>
      <th>sex+age3 vs null</th>
      <td>+0.1420 [+0.1104; +0.1734]</td>
      <td>+0.1064 [+0.0725; +0.1464]</td>
      <td>-0.0233 [-0.0340; -0.0143]</td>
    </tr>
    <tr>
      <th>sex+age3 vs sex</th>
      <td>+0.0292 [+0.0162; +0.0418]</td>
      <td>+0.0414 [+0.0227; +0.0618]</td>
      <td>-0.0058 [-0.0090; -0.0025]</td>
    </tr>
  </tbody>
</table>
</div>



<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead tr th {
        text-align: left;
    }

    .dataframe thead tr:last-of-type th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr>
      <th></th>
      <th colspan="2" halign="left">logloss</th>
      <th colspan="2" halign="left">auc</th>
      <th colspan="2" halign="left">auc_pr</th>
    </tr>
    <tr>
      <th></th>
      <th>mean</th>
      <th>std</th>
      <th>mean</th>
      <th>std</th>
      <th>mean</th>
      <th>std</th>
    </tr>
    <tr>
      <th>block</th>
      <th></th>
      <th></th>
      <th></th>
      <th></th>
      <th></th>
      <th></th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>null</th>
      <td>0.509</td>
      <td>0.007</td>
      <td>0.500</td>
      <td>0.000</td>
      <td>0.206</td>
      <td>0.005</td>
    </tr>
    <tr>
      <th>sex</th>
      <td>0.491</td>
      <td>0.007</td>
      <td>0.615</td>
      <td>0.002</td>
      <td>0.266</td>
      <td>0.006</td>
    </tr>
    <tr>
      <th>sex+age</th>
      <td>0.487</td>
      <td>0.007</td>
      <td>0.639</td>
      <td>0.005</td>
      <td>0.300</td>
      <td>0.006</td>
    </tr>
    <tr>
      <th>sex+age3</th>
      <td>0.485</td>
      <td>0.006</td>
      <td>0.643</td>
      <td>0.005</td>
      <td>0.308</td>
      <td>0.008</td>
    </tr>
  </tbody>
</table>
</div>




![png](h2_demographics_files/h2_demographics_30_8.png)




```python
# Liczby do wniosku (sekcja 7): wszystko z cache, CI 95%
def ci(r, nd=2):
    return f"{r['or']:.{nd}f} [{r['or_lo']:.{nd}f}; {r['or_hi']:.{nd}f}]"


rows = []
mx = R["z1_matrix"].set_index(["sender_sex", "receiver_sex"])
for a, b in (("F", "F"), ("F", "M"), ("M", "F"), ("M", "M")):
    r = mx.loc[(a, b)]
    rows.append(
        {
            "wniosek": f"P(prawy) {a}->{b}",
            "estymator": "bootstrap po nadawcach",
            "wartość [95% CI]": f"{r['rate']:.1%} [{r['ci_low']:.1%}; {r['ci_high']:.1%}]",
        }
    )
rows.append(
    {
        "wniosek": "różnica F->F minus F->M (p.p.)",
        "estymator": "z macierzy",
        "wartość [95% CI]": f"{100 * (mx.loc[('F', 'F'), 'rate'] - mx.loc[('F', 'M'), 'rate']):.1f}",  # noqa: E501
    }
)
rows.append(
    {
        "wniosek": "różnica M->F minus M->M (p.p.)",
        "estymator": "z macierzy",
        "wartość [95% CI]": f"{100 * (mx.loc[('M', 'F'), 'rate'] - mx.loc[('M', 'M'), 'rate']):.1f}",  # noqa: E501
    }
)
for _, r in R["or_crude"].iterrows():
    rows.append(
        {
            "wniosek": f"OR ta sama vs inna płeć, nadawcy {r['sender_sex']}, surowy",
            "estymator": "pooled",
            "wartość [95% CI]": f"{r['odds_ratio']:.3f} [{r['ci_low']:.3f}; {r['ci_high']:.3f}]",
        }
    )
for _, r in R["or_adjusted"].iterrows():
    rows.append(
        {
            "wniosek": f"OR ta sama vs inna płeć, nadawcy {r['sender_sex']}, z kontrolami",
            "estymator": "pooled",
            "wartość [95% CI]": f"{r['odds_ratio']:.3f} [{r['ci_low']:.3f}; {r['ci_high']:.3f}]",
        }
    )
for tag, lab in (("bare", "bez kontroli"), ("controls", "z kontrolami")):
    d = R[f"z1_derived_{tag}"]
    src = R[f"z1_fit_{tag}"]["pm"].get("glmm_source")
    for _, r in d.iterrows():
        if r["quantity"].split(":")[0] in ("pi", "h", "gap_F", "gap_M") or r["quantity"].startswith(
            "ratio"
        ):
            est = r["estimator"] if not r["estimator"].startswith("GLMM") else f"GLMM ({src})"
            rows.append(
                {
                    "wniosek": f"Z1 {lab}: {r['quantity']}",
                    "estymator": est,
                    "wartość [95% CI]": ci(r),
                }
            )
for key in ("dir|fe=1", "dir|fe=0", "linear|fe=1"):
    t = h2_audit.term_table(z2[key], key)
    for term in ("older_per_band", "younger_per_band", "same_band"):
        for _, r in t[t["term"] == term].iterrows():
            rows.append(
                {
                    "wniosek": f"Z2 {key}: {term}",
                    "estymator": r["estimator"] + f" ({z2[key].get('glmm_source')})"
                    if r["estimator"].startswith("GLMM")
                    else r["estimator"],
                    "wartość [95% CI]": ci(r),
                }
            )
if "z2_bridge" in R:
    for _, r in R["z2_bridge"].iterrows():
        rows.append(
            {
                "wniosek": f"most do H1, {r['step']}: {r['term']}",
                "estymator": "pooled",
                "wartość [95% CI]": ci(r),
            }
        )
for g in ("sender", "receiver"):
    cv = R[f"z4_cv_{g}"]
    for _, r in cv["metrics"].iterrows():
        if r["block"] in ("sex", "sex+age3", "null"):
            rows.append(
                {
                    "wniosek": f"CV po {g}: {r['block']} {r['metric']}",
                    "estymator": "OOF zbiorczo",
                    "wartość [95% CI]": f"{r['value']:.4f} [{r['ci_low']:.4f}; {r['ci_high']:.4f}]",
                }
            )
    for _, r in cv["deltas"].iterrows():
        if r["comparison"] == "sex+age3 vs sex":
            rows.append(
                {
                    "wniosek": f"CV po {g}: Δ {r['comparison']} {r['metric']}",
                    "estymator": "bootstrap po nadawcach",
                    "wartość [95% CI]": f"{r['delta']:+.4f} [{r['ci_low']:+.4f}; {r['ci_high']:+.4f}]",  # noqa: E501
                }
            )
pd.set_option("display.max_colwidth", 80)
pd.set_option("display.max_rows", 300)
display(pd.DataFrame(rows).set_index("wniosek"))
```


<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>estymator</th>
      <th>wartość [95% CI]</th>
    </tr>
    <tr>
      <th>wniosek</th>
      <th></th>
      <th></th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>P(prawy) F-&gt;F</th>
      <td>bootstrap po nadawcach</td>
      <td>20.0% [17.4%; 23.0%]</td>
    </tr>
    <tr>
      <th>P(prawy) F-&gt;M</th>
      <td>bootstrap po nadawcach</td>
      <td>8.5% [6.2%; 11.1%]</td>
    </tr>
    <tr>
      <th>P(prawy) M-&gt;F</th>
      <td>bootstrap po nadawcach</td>
      <td>29.6% [24.8%; 34.5%]</td>
    </tr>
    <tr>
      <th>P(prawy) M-&gt;M</th>
      <td>bootstrap po nadawcach</td>
      <td>19.9% [16.2%; 24.0%]</td>
    </tr>
    <tr>
      <th>różnica F-&gt;F minus F-&gt;M (p.p.)</th>
      <td>z macierzy</td>
      <td>11.5</td>
    </tr>
    <tr>
      <th>różnica M-&gt;F minus M-&gt;M (p.p.)</th>
      <td>z macierzy</td>
      <td>9.7</td>
    </tr>
    <tr>
      <th>OR ta sama vs inna płeć, nadawcy F, surowy</th>
      <td>pooled</td>
      <td>2.645 [2.063; 3.390]</td>
    </tr>
    <tr>
      <th>OR ta sama vs inna płeć, nadawcy M, surowy</th>
      <td>pooled</td>
      <td>0.602 [0.498; 0.729]</td>
    </tr>
    <tr>
      <th>OR ta sama vs inna płeć, nadawcy O, surowy</th>
      <td>pooled</td>
      <td>1.074 [0.490; 2.355]</td>
    </tr>
    <tr>
      <th>OR ta sama vs inna płeć, nadawcy F, z kontrolami</th>
      <td>pooled</td>
      <td>2.439 [1.909; 3.116]</td>
    </tr>
    <tr>
      <th>OR ta sama vs inna płeć, nadawcy M, z kontrolami</th>
      <td>pooled</td>
      <td>0.657 [0.541; 0.799]</td>
    </tr>
    <tr>
      <th>OR ta sama vs inna płeć, nadawcy O, z kontrolami</th>
      <td>pooled</td>
      <td>1.143 [0.473; 2.759]</td>
    </tr>
    <tr>
      <th>Z1 bez kontroli: pi: popularność profili F (przy symetrii)</th>
      <td>pooled (populacyjne)</td>
      <td>2.13 [1.81; 2.51]</td>
    </tr>
    <tr>
      <th>Z1 bez kontroli: h: premia za własną płeć (przy symetrii)</th>
      <td>pooled (populacyjne)</td>
      <td>1.26 [1.08; 1.48]</td>
    </tr>
    <tr>
      <th>Z1 bez kontroli: gap_F: odbiorca F vs M, nadawcy F</th>
      <td>pooled (populacyjne)</td>
      <td>2.69 [2.08; 3.48]</td>
    </tr>
    <tr>
      <th>Z1 bez kontroli: gap_M: odbiorca F vs M, nadawcy M</th>
      <td>pooled (populacyjne)</td>
      <td>1.69 [1.39; 2.05]</td>
    </tr>
    <tr>
      <th>Z1 bez kontroli: ratio_of_gaps = 2h (bez założeń)</th>
      <td>pooled (populacyjne)</td>
      <td>1.59 [1.16; 2.18]</td>
    </tr>
    <tr>
      <th>Z1 bez kontroli: pi: popularność profili F (przy symetrii)</th>
      <td>GLMM (lme4 (glmer, nAGQ=0))</td>
      <td>3.91 [3.47; 4.39]</td>
    </tr>
    <tr>
      <th>Z1 bez kontroli: h: premia za własną płeć (przy symetrii)</th>
      <td>GLMM (lme4 (glmer, nAGQ=0))</td>
      <td>1.39 [1.32; 1.47]</td>
    </tr>
    <tr>
      <th>Z1 bez kontroli: gap_F: odbiorca F vs M, nadawcy F</th>
      <td>GLMM (lme4 (glmer, nAGQ=0))</td>
      <td>5.43 [4.75; 6.21]</td>
    </tr>
    <tr>
      <th>Z1 bez kontroli: gap_M: odbiorca F vs M, nadawcy M</th>
      <td>GLMM (lme4 (glmer, nAGQ=0))</td>
      <td>2.81 [2.48; 3.18]</td>
    </tr>
    <tr>
      <th>Z1 bez kontroli: ratio_of_gaps = 2h (bez założeń)</th>
      <td>GLMM (lme4 (glmer, nAGQ=0))</td>
      <td>1.93 [1.73; 2.16]</td>
    </tr>
    <tr>
      <th>Z1 z kontrolami: pi: popularność profili F (przy symetrii)</th>
      <td>pooled (populacyjne)</td>
      <td>1.91 [1.63; 2.25]</td>
    </tr>
    <tr>
      <th>Z1 z kontrolami: h: premia za własną płeć (przy symetrii)</th>
      <td>pooled (populacyjne)</td>
      <td>1.25 [1.07; 1.47]</td>
    </tr>
    <tr>
      <th>Z1 z kontrolami: gap_F: odbiorca F vs M, nadawcy F</th>
      <td>pooled (populacyjne)</td>
      <td>2.40 [1.87; 3.09]</td>
    </tr>
    <tr>
      <th>Z1 z kontrolami: gap_M: odbiorca F vs M, nadawcy M</th>
      <td>pooled (populacyjne)</td>
      <td>1.53 [1.25; 1.86]</td>
    </tr>
    <tr>
      <th>Z1 z kontrolami: ratio_of_gaps = 2h (bez założeń)</th>
      <td>pooled (populacyjne)</td>
      <td>1.57 [1.15; 2.17]</td>
    </tr>
    <tr>
      <th>Z1 z kontrolami: pi: popularność profili F (przy symetrii)</th>
      <td>GLMM (GPBoost)</td>
      <td>3.40 [3.07; 3.77]</td>
    </tr>
    <tr>
      <th>Z1 z kontrolami: h: premia za własną płeć (przy symetrii)</th>
      <td>GLMM (GPBoost)</td>
      <td>1.39 [1.31; 1.47]</td>
    </tr>
    <tr>
      <th>Z1 z kontrolami: gap_F: odbiorca F vs M, nadawcy F</th>
      <td>GLMM (GPBoost)</td>
      <td>4.71 [4.16; 5.34]</td>
    </tr>
    <tr>
      <th>Z1 z kontrolami: gap_M: odbiorca F vs M, nadawcy M</th>
      <td>GLMM (GPBoost)</td>
      <td>2.45 [2.19; 2.74]</td>
    </tr>
    <tr>
      <th>Z1 z kontrolami: ratio_of_gaps = 2h (bez założeń)</th>
      <td>GLMM (GPBoost)</td>
      <td>1.92 [1.72; 2.15]</td>
    </tr>
    <tr>
      <th>Z2 dir|fe=1: older_per_band</th>
      <td>pooled (populacyjne)</td>
      <td>0.69 [0.61; 0.77]</td>
    </tr>
    <tr>
      <th>Z2 dir|fe=1: older_per_band</th>
      <td>GLMM (warunkowe) (lme4 (glmer, nAGQ=0))</td>
      <td>0.49 [0.44; 0.53]</td>
    </tr>
    <tr>
      <th>Z2 dir|fe=1: younger_per_band</th>
      <td>pooled (populacyjne)</td>
      <td>0.96 [0.86; 1.07]</td>
    </tr>
    <tr>
      <th>Z2 dir|fe=1: younger_per_band</th>
      <td>GLMM (warunkowe) (lme4 (glmer, nAGQ=0))</td>
      <td>0.92 [0.84; 1.01]</td>
    </tr>
    <tr>
      <th>Z2 dir|fe=1: same_band</th>
      <td>pooled (populacyjne)</td>
      <td>1.03 [0.90; 1.17]</td>
    </tr>
    <tr>
      <th>Z2 dir|fe=1: same_band</th>
      <td>GLMM (warunkowe) (lme4 (glmer, nAGQ=0))</td>
      <td>1.00 [0.89; 1.11]</td>
    </tr>
    <tr>
      <th>Z2 dir|fe=0: older_per_band</th>
      <td>pooled (populacyjne)</td>
      <td>0.58 [0.47; 0.72]</td>
    </tr>
    <tr>
      <th>Z2 dir|fe=0: older_per_band</th>
      <td>GLMM (warunkowe) (lme4 (glmer, nAGQ=0))</td>
      <td>0.48 [0.44; 0.53]</td>
    </tr>
    <tr>
      <th>Z2 dir|fe=0: younger_per_band</th>
      <td>pooled (populacyjne)</td>
      <td>0.94 [0.78; 1.13]</td>
    </tr>
    <tr>
      <th>Z2 dir|fe=0: younger_per_band</th>
      <td>GLMM (warunkowe) (lme4 (glmer, nAGQ=0))</td>
      <td>0.94 [0.86; 1.03]</td>
    </tr>
    <tr>
      <th>Z2 dir|fe=0: same_band</th>
      <td>pooled (populacyjne)</td>
      <td>0.77 [0.56; 1.06]</td>
    </tr>
    <tr>
      <th>Z2 dir|fe=0: same_band</th>
      <td>GLMM (warunkowe) (lme4 (glmer, nAGQ=0))</td>
      <td>1.00 [0.90; 1.12]</td>
    </tr>
    <tr>
      <th>Z2 linear|fe=1: same_band</th>
      <td>pooled (populacyjne)</td>
      <td>1.03 [0.90; 1.17]</td>
    </tr>
    <tr>
      <th>Z2 linear|fe=1: same_band</th>
      <td>GLMM (warunkowe) (lme4 (glmer, nAGQ=0))</td>
      <td>1.00 [0.89; 1.11]</td>
    </tr>
    <tr>
      <th>most do H1, 1. próba H1 (92 754), SE po nadawcy: younger_by_2plus</th>
      <td>pooled</td>
      <td>0.99 [0.81; 1.20]</td>
    </tr>
    <tr>
      <th>most do H1, 1. próba H1 (92 754), SE po nadawcy: younger_by_1</th>
      <td>pooled</td>
      <td>0.97 [0.87; 1.09]</td>
    </tr>
    <tr>
      <th>most do H1, 1. próba H1 (92 754), SE po nadawcy: older_by_1</th>
      <td>pooled</td>
      <td>0.62 [0.56; 0.68]</td>
    </tr>
    <tr>
      <th>most do H1, 1. próba H1 (92 754), SE po nadawcy: older_by_2plus</th>
      <td>pooled</td>
      <td>0.36 [0.29; 0.43]</td>
    </tr>
    <tr>
      <th>most do H1, 2. próba H2 (93 717), SE po nadawcy: younger_by_2plus</th>
      <td>pooled</td>
      <td>1.00 [0.82; 1.21]</td>
    </tr>
    <tr>
      <th>most do H1, 2. próba H2 (93 717), SE po nadawcy: younger_by_1</th>
      <td>pooled</td>
      <td>0.97 [0.87; 1.09]</td>
    </tr>
    <tr>
      <th>most do H1, 2. próba H2 (93 717), SE po nadawcy: older_by_1</th>
      <td>pooled</td>
      <td>0.62 [0.57; 0.68]</td>
    </tr>
    <tr>
      <th>most do H1, 2. próba H2 (93 717), SE po nadawcy: older_by_2plus</th>
      <td>pooled</td>
      <td>0.35 [0.29; 0.43]</td>
    </tr>
    <tr>
      <th>most do H1, 3. + klastry nadawca i odbiorca: younger_by_2plus</th>
      <td>pooled</td>
      <td>1.00 [0.80; 1.24]</td>
    </tr>
    <tr>
      <th>most do H1, 3. + klastry nadawca i odbiorca: younger_by_1</th>
      <td>pooled</td>
      <td>0.97 [0.86; 1.10]</td>
    </tr>
    <tr>
      <th>most do H1, 3. + klastry nadawca i odbiorca: older_by_1</th>
      <td>pooled</td>
      <td>0.62 [0.55; 0.70]</td>
    </tr>
    <tr>
      <th>most do H1, 3. + klastry nadawca i odbiorca: older_by_2plus</th>
      <td>pooled</td>
      <td>0.35 [0.29; 0.44]</td>
    </tr>
    <tr>
      <th>most do H1, 4. + kontrole: para płci, miasto: younger_by_2plus</th>
      <td>pooled</td>
      <td>0.87 [0.70; 1.07]</td>
    </tr>
    <tr>
      <th>most do H1, 4. + kontrole: para płci, miasto: younger_by_1</th>
      <td>pooled</td>
      <td>0.92 [0.82; 1.04]</td>
    </tr>
    <tr>
      <th>most do H1, 4. + kontrole: para płci, miasto: older_by_1</th>
      <td>pooled</td>
      <td>0.67 [0.59; 0.74]</td>
    </tr>
    <tr>
      <th>most do H1, 4. + kontrole: para płci, miasto: older_by_2plus</th>
      <td>pooled</td>
      <td>0.41 [0.33; 0.50]</td>
    </tr>
    <tr>
      <th>CV po sender: null logloss</th>
      <td>OOF zbiorczo</td>
      <td>0.5089 [0.4788; 0.5417]</td>
    </tr>
    <tr>
      <th>CV po sender: null auc</th>
      <td>OOF zbiorczo</td>
      <td>0.5000 [0.5000; 0.5000]</td>
    </tr>
    <tr>
      <th>CV po sender: null auc_pr</th>
      <td>OOF zbiorczo</td>
      <td>0.2062 [0.1839; 0.2306]</td>
    </tr>
    <tr>
      <th>CV po sender: sex logloss</th>
      <td>OOF zbiorczo</td>
      <td>0.4946 [0.4651; 0.5263]</td>
    </tr>
    <tr>
      <th>CV po sender: sex auc</th>
      <td>OOF zbiorczo</td>
      <td>0.5941 [0.5649; 0.6239]</td>
    </tr>
    <tr>
      <th>CV po sender: sex auc_pr</th>
      <td>OOF zbiorczo</td>
      <td>0.2527 [0.2214; 0.2909]</td>
    </tr>
    <tr>
      <th>CV po sender: sex+age3 logloss</th>
      <td>OOF zbiorczo</td>
      <td>0.4901 [0.4603; 0.5209]</td>
    </tr>
    <tr>
      <th>CV po sender: sex+age3 auc</th>
      <td>OOF zbiorczo</td>
      <td>0.6288 [0.5968; 0.6587]</td>
    </tr>
    <tr>
      <th>CV po sender: sex+age3 auc_pr</th>
      <td>OOF zbiorczo</td>
      <td>0.2858 [0.2485; 0.3304]</td>
    </tr>
    <tr>
      <th>CV po sender: Δ sex+age3 vs sex logloss</th>
      <td>bootstrap po nadawcach</td>
      <td>-0.0045 [-0.0078; -0.0010]</td>
    </tr>
    <tr>
      <th>CV po sender: Δ sex+age3 vs sex auc</th>
      <td>bootstrap po nadawcach</td>
      <td>+0.0347 [+0.0175; +0.0525]</td>
    </tr>
    <tr>
      <th>CV po sender: Δ sex+age3 vs sex auc_pr</th>
      <td>bootstrap po nadawcach</td>
      <td>+0.0331 [+0.0202; +0.0475]</td>
    </tr>
    <tr>
      <th>CV po receiver: null logloss</th>
      <td>OOF zbiorczo</td>
      <td>0.5089 [0.4788; 0.5417]</td>
    </tr>
    <tr>
      <th>CV po receiver: null auc</th>
      <td>OOF zbiorczo</td>
      <td>0.5000 [0.5000; 0.5000]</td>
    </tr>
    <tr>
      <th>CV po receiver: null auc_pr</th>
      <td>OOF zbiorczo</td>
      <td>0.2062 [0.1839; 0.2306]</td>
    </tr>
    <tr>
      <th>CV po receiver: sex logloss</th>
      <td>OOF zbiorczo</td>
      <td>0.4914 [0.4623; 0.5224]</td>
    </tr>
    <tr>
      <th>CV po receiver: sex auc</th>
      <td>OOF zbiorczo</td>
      <td>0.6128 [0.5880; 0.6401]</td>
    </tr>
    <tr>
      <th>CV po receiver: sex auc_pr</th>
      <td>OOF zbiorczo</td>
      <td>0.2712 [0.2349; 0.3105]</td>
    </tr>
    <tr>
      <th>CV po receiver: sex+age3 logloss</th>
      <td>OOF zbiorczo</td>
      <td>0.4856 [0.4573; 0.5155]</td>
    </tr>
    <tr>
      <th>CV po receiver: sex+age3 auc</th>
      <td>OOF zbiorczo</td>
      <td>0.6420 [0.6104; 0.6734]</td>
    </tr>
    <tr>
      <th>CV po receiver: sex+age3 auc_pr</th>
      <td>OOF zbiorczo</td>
      <td>0.3126 [0.2648; 0.3657]</td>
    </tr>
    <tr>
      <th>CV po receiver: Δ sex+age3 vs sex logloss</th>
      <td>bootstrap po nadawcach</td>
      <td>-0.0058 [-0.0090; -0.0025]</td>
    </tr>
    <tr>
      <th>CV po receiver: Δ sex+age3 vs sex auc</th>
      <td>bootstrap po nadawcach</td>
      <td>+0.0292 [+0.0162; +0.0418]</td>
    </tr>
    <tr>
      <th>CV po receiver: Δ sex+age3 vs sex auc_pr</th>
      <td>bootstrap po nadawcach</td>
      <td>+0.0414 [+0.0227; +0.0618]</td>
    </tr>
  </tbody>
</table>
</div>


## 7. Wniosek

### Wniosek (eksploracyjny)

**Prawy swipe przewidują głównie para płci i wiek odbiorcy względem nadawcy; ocena jest warunkowa na ekspozycji.**
Opisujemy zachowanie w aplikacji wśród profili, które feed pokazał (G1), czyli korelacje, nie preferencje
ani przyczyny. Liczby poniżej są w komórce „Liczby do wniosku" wyżej; przy każdym OR podany jest
estymator: **pooled** = populacyjny („przeciętna para"), **GLMM** = warunkowy („ta sama para nadawca-odbiorca";
błędy standardowe z `lme4`, a gdy GPBoost je zwrócił, jak w Z1 z kontrolami, z GPBoost; źródło jest w tabeli). OR z różnych estymatorów **nie są porównywalne**: GLMM jest dalej od 1, bo
nadawcy bardzo różnią się chęcią swipe'owania (wariancja efektu nadawcy 7,5).

#### Płeć: co widać

| Nadawca → odbiorca | P(prawy) [95% CI, bootstrap po nadawcach] |
|---|---|
| kobiety → kobiety | 20,0% [17,4; 23,0] |
| kobiety → mężczyźni | 8,5% [6,2; 11,1] |
| mężczyźni → kobiety | 29,6% [24,8; 34,5] |
| mężczyźni → mężczyźni | 19,9% [16,2; 24,0] |

- **Profile kobiet dostają więcej prawych swipe'ów od obu grup nadawców.** Kobiety swipe'ują w prawo
  kobiety o 11,5 p.p. częściej niż mężczyzn (OR pooled 2,65 [2,06; 3,39]); mężczyźni kobiety o 9,7 p.p. częściej
  niż mężczyzn (OR „ta sama vs inna płeć" 0,60 [0,50; 0,73], pooled). Po kontroli wieku i miasta: 2,44 [1,91; 3,12]
  i 0,66 [0,54; 0,80] (pooled).
- **Da się to częściowo rozdzielić, ale tylko przy założeniu.** W tabeli 2×2 identyfikowany jest **jeden**
  kontrast: iloraz luk „odbiorca F vs M" u kobiet i u mężczyzn, `exp(2h)` = 1,59 [1,16; 2,18] (pooled; GLMM
  1,93 [1,73; 2,16]). Znaczy to, że luka jest u kobiet wyraźnie większa niż u mężczyzn, **bez** żadnych założeń.
  Jeśli dodatkowo przyjmiemy, że popularność profili kobiet i premia za własną płeć są takie same dla obu
  płci nadawców, to: popularność profili kobiet `π`: OR 2,13 [1,81; 2,51] (pooled; GLMM 3,91 [3,47; 4,39]),
  premia za własną płeć `h`: OR 1,26 [1,08; 1,48] (pooled; GLMM 1,39 [1,32; 1,47]). Wstępny rachunek
  (0,76 logitu i 0,22) potwierdził się modelem. **Większość różnicy to więc ogólnie większa liczba prawych
  swipe'ów dla profili kobiet, a premia za własną płeć jest mniejsza** (w skali logitu ok. 3 razy). Osobnych premii
  dla kobiet i mężczyzn (`h_F`, `h_M`) z tych danych nie umiemy wyznaczyć. „Popularność profili kobiet"
  to nazwa zbiorcza: `receiver_F` jest skorelowane z innymi cechami odbiorcy.
- **Z kontrolami wieku i miasta wynik jest podobny:** `π` 1,91 [1,63; 2,25], `h` 1,25 [1,07; 1,47] (pooled).
- **To nie jest twarda bramka:** kobiety dały mężczyznom 8,5% prawych swipe'ów, nie zero.
- **Płeć `O`:** poza modelem (G16). W macierzy komórki są małe i niestabilne, wniosku nie ma.

#### Wiek: kara za starszego odbiorcę, nie preferencja podobnego wieku

- Nadawcy 18–20: odsetek prawych maleje z 20,5% (to samo pasmo) przez 13,7% i 9,5% do 6,6% (odbiorcy 27+).
  Nadawcy 27+ swipe'ują podobnie we wszystkich pasmach (21,5–25,3%, przedziały szerokie).
- **OR starszego odbiorcy na jedno pasmo różnicy:** pooled z efektami stałymi pasma nadawcy 0,69 [0,61; 0,77]
  (bez nich 0,58 [0,47; 0,72]); GLMM 0,49 [0,44; 0,53]. **Młodszy odbiorca:** pooled 0,96 [0,86; 1,07],
  GLMM 0,92 [0,84; 1,01], czyli brak wyraźnej kary. **To samo pasmo:** pooled 1,03 [0,90; 1,17], GLMM 1,00
  [0,89; 1,11], czyli brak premii za zgodność pasma.
- **Spójność z H1:** starszy o 1 pasmo OR 0,62 [0,57; 0,68] (próba H1), 0,62 [0,57; 0,68] (próba H2,
  93 717), 0,62 [0,55; 0,70] (+ klastry po odbiorcach), **0,67 [0,59; 0,74]** (+ kontrole płci i miasta, pooled);
  starszy o 2+ pasma 0,36 → 0,35 → 0,35 → **0,41 [0,33; 0,50]**; młodszy o 1: 0,97 → 0,97 → 0,97 → 0,92 [0,82; 1,04].
  Różnica względem H1 wynika prawie wyłącznie z kontroli (para płci jest skorelowana z wiekiem), nie z próby
  ani z klastrowania.

#### Poza próbą (nowy nadawca / nowy odbiorca)

- AUC (zbiorczo, CI po nadawcach): sama płeć 0,59 [0,56; 0,62] (nowy odbiorca 0,61 [0,59; 0,64]),
  płeć + wiek 0,63 [0,60; 0,66] (nowy odbiorca 0,64 [0,61; 0,67]); AUC-PR płeć + wiek 0,29 [0,25; 0,33] przy
  odsetku bazowym 0,21.
- **Wiek dodaje do płci mało, ale mierzalnie** (sparowane różnice, nowy nadawca): Δ log loss −0,0045
  [−0,0078; −0,0010], Δ AUC +0,035 [0,018; 0,053], Δ AUC-PR +0,033 [0,020; 0,048]; nowy odbiorca: −0,0058
  [−0,0090; −0,0025], +0,029 [0,016; 0,042], +0,041 [0,023; 0,062]. To **zmiana wobec wersji sprzed audytu**,
  która uznawała wkład wieku za mieszczący się w szumie (porównanie z rozrzutem między foldami, nie
  sparowane). Przewidywanie pozostaje umiarkowane (AUC 0,63–0,64).

### Co jest konfirmacyjne, eksploracyjne i post hoc

- **Konfirmacyjne:** nic. H2 jest eksploracyjne, bo macierz płci widzieliśmy przed sformułowaniem hipotezy (D17).
- **Pre-rejestrowane w karcie M1 (ale w części eksploracyjnej):** OR ta sama vs inna płeć według płci nadawcy,
  model z interakcją płci i `|Δ wieku|`, `Δ wieku` ze znakiem, 6 scenariuszy wrażliwości, foldy po nadawcach.
- **Post hoc (audyt):** dekompozycja `π`/`h` z założeniem identyfikacyjnym, GLMM (`lme4`), efekty stałe
  nadawcy, macierz wieku, efekty stałe pasma, porównanie z H1, AUC-PR, foldy po odbiorcach, bootstrap różnic,
  blok `sex+age3`, stały predyktor w modelu null.

### Ograniczenia

- **Ekspozycja (G1):** widzimy tylko pary, które feed pokazał; filtry i ranking mogą zawężać zmienność płci i wieku.
- **Korelacja, nie preferencja:** „popularność profili kobiet" i „premia za własną płeć" to etykiety przy założeniu symetrii.
- **GLMM ma za wąskie przedziały dla efektów zależnych od nadawcy** (brak losowych nachyleń; np. `h`: GLMM
  [1,32; 1,47] vs pooled [1,08; 1,48]). Dla wniosków o `h` ufamy szerszemu przedziałowi pooled.
- **Płeć `O`** jest mała i często powstaje przez zmianę płci (G8, G16); wiek znamy tylko jako pasmo i dominuje 18–20 (G13); próba jest wąska (G6).
- **As-of (D7):** ok. połowa swipe'ów ma cechy z pierwszej wersji profilu (nie da się rozstrzygnąć, czy przed zmianą); wpływu nie oszacowaliśmy ilościowo (zob. `docs/h2/open-questions.md`).
- Prawy swipe to nie decyzja o wspólnym wynajmie (G9). Mamy tylko dzień, bez godzin (G3).


```python
# Zapis wykresów (tylko z cache): reports/h2/figures/*.png
paths = h2_figs.save_all(R, "../reports/h2/figures")
print([p.name for p in paths])
```

    ['sex_matrix.png', 'sex_decomp_bare.png', 'sex_decomp_controls.png', 'age_matrix.png', 'age_or.png', 'estimators.png', 'cv_deltas.png', 'bridge.png']
