# H1: styl życia a wiek i zainteresowania w predykcji prawego swipe'a

**Wersja po rebase na kontrakt danych v1 (2026-11-09)** (gałąź `fix/h1-rebase-v1`): dane z końcowymi decyzjami walidacji tagów (konsensus A + B + scalenia). Poprzednia wersja (po audycie 2026-11-08, mapowanie agenta = **v0**): `docs/h1/audit-fixes-2026-11-08.md`.
Zmiany, tabela *problem → ustalenie → zmiana → liczby v0 → v1* i oznaczenie „pre-rejestrowana / post hoc (walidacja tagów)”: `docs/h1/rebase-v1-2026-11-09.md`; kontrakt i hasze: `docs/data-contract-v1.md`; otwarte decyzje: `docs/h1/open-questions.md`.

## O co pytamy (po ludzku)

W aplikacji osoba **A** przegląda profil osoby **B** i przesuwa go w prawo (zainteresowana) albo w lewo (nie).
Hipoteza **H1** pyta: **czy zgodność stylu życia przewiduje prawy swipe silniej niż zgodność wieku i zainteresowań?**
Badamy **prawy swipe w aplikacji**, a nie faktyczny najem (D1); język jest ostrożny: „jest związane z”, „przewiduje”.

## Kryterium z karty M1 (sekcja 4, H1)

H1 jest potwierdzona, jeśli przyrost jakości dopasowania po dodaniu stylu życia jest **większy** niż po dodaniu wieku i zainteresowań,
a **przedział ufności różnicy nie obejmuje zera**. Wynik negatywny jest pełnoprawnym wynikiem. W tym notebooku to kryterium
sprawdzamy bezpośrednio: bootstrap klastrowany po nadawcach i po odbiorcach (szerszy z przedziałów = konserwatywny), obie kolejności
włączania bloków oraz walidacja krzyżowa po nadawcach ze sparowanymi różnicami.

## Jednostka, zmienna wynikowa, estymator

Jeden wiersz = jeden skierowany swipe A→B na profil; `y_right` = 1 dla prawego swipe'a. Regresja logistyczna; błędy standardowe
w modelu pełnym klastrowane dwustronnie (nadawca, odbiorca; **D18**). Log-wiarygodność nie zależy od estymatora wariancji, ale
**zakłada niezależne obserwacje**, więc same wartości ΔLL zawyżają siłę dowodu; dlatego o kryterium rozstrzygają przedziały z bootstrapu klastrowego.

## Specyfikacja po audycie

- **Kontrole identyczne we wszystkich modelach (Z1):** 8 dummies `sex_pair` (nadawca→odbiorca, referencja F→F; Z2) oraz `city_same`, `city_diff`.
- **Blok wieku (Z3):** `same_band`, `age_band_diff_abs` (odległość), `age_band_diff` (kierunek: odbiorca − nadawca). Wariant z `|diff|²` i z efektami stałymi pasma nadawcy w analizie wrażliwości.
- **Blok zainteresowań:** `interests_jaccard`, `interests_shared_n`, `interests_count_diff_abs`. Wariant z IDF-Jaccardem i z kontrolą sufitu 9 tagów (Z6).
- **Blok stylu życia:** `lifestyle_agree_ratio`, `lifestyle_tag_conflict`, `lifestyle_shared_tags_n` (+ analiza per pole, Z7).
- Wszystkie modele liczone na **tej samej próbie kompletnych przypadków** (n podany w lejku, Z8).

## Decyzje zespołu zastosowane tutaj

(`docs/prompts/m1-generation-plan.md`, `docs/codebook.md`): cechy z wersji profilu z dnia swipe'a (**D7**), bez Hyderabadu (**D10**),
płeć `O` osobno (**D8**), pasma 27+ połączone (**D9**), bez wykluczania kont skrajnych w analizie głównej (**D6**),
tagi stylu życia uzupełniają braki pól strukturalnych (**D12, D13**; klasyfikacja tagów i scalenia: końcowe decyzje walidacji tagów, jeden recenzent), obie kolejności włączania bloków (**D16**), foldy po użytkownikach (**D18**).

## Prywatność (G12)

Żadne pola `bio` nie są wczytywane. Do raportu trafiają wyłącznie agregaty; komórki z mniej niż 5 użytkownikami są tłumione.
Zbiór analityczny zawiera zbiory kanonicznych tagów hobby (kategorie, nie tekst użytkownika) i jest poza gitem.


```python
import json
import pickle
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from IPython.display import Image

from rentfriends import h1, h1_audit, h1_rebase, h1_v1
from rentfriends.dataset_h1 import weighted_jaccard
from rentfriends.tagval_prep import sha256_file

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 30)
pd.set_option("display.float_format", lambda v: f"{v:.4f}")

SEED = 42  # stałe ziarno: bootstrap, permutacje, foldy CV
N_BOOT = 1000  # bootstrap klastrowy (>= 500 wg zadania)
N_BOOT_CV = 1000  # B >= 1000 także dla CV (w audycie 500)
N_PERM = 500
N_FOLDS = 5

PURPLE, PURPLE_INK, BLUE, GRAY, HAIR, CORAL = (
    "#A247E3",
    "#8B34C4",
    "#234CE0",
    "#595959",
    "#D5D2CB",
    "#D9534F",
)

DATA_DIR = Path("../data/processed")
DOCS_DIR = Path("../docs")
REBASE_DIR = Path("../reports/h1/rebase")
```

## 1. Wczytanie danych (kontrakt v1)

Zbiór `h1_analysis_dataset_v1.parquet` (cechy as-of wg **D7**, bez Hyderabadu **D10**, tagi oczyszczone wg **D12/D13**; klasyfikacja i mapowanie tagów: końcowe decyzje walidacji tagów, `docs/data-contract-v1.md`). Schemat i liczba wierszy jak w v0 (49 kolumn, 94 295 swipe'ów); zmieniają się tylko cechy pochodne od tagów. Sumy kontrolne v0 i v1 sprawdzane są względem `docs/data-contract-v1.md`.


```python
for path in (DATA_DIR / h1_v1.V0_FILE, DATA_DIR / h1_v1.V1_FILE):
    digest = sha256_file(path)
    assert digest in (DOCS_DIR / "data-contract-v1.md").read_text(encoding="utf-8"), path.name
    print(f"{path.name}: SHA-256 {digest[:16]}… zgodny z docs/data-contract-v1.md")

df = h1_v1.load_v1(DATA_DIR)
print(f"Wczytano {df.shape[0]:,} obserwacji, {df.shape[1]} kolumn.")

# Kontrole prywatności i filtrów
assert not any("bio" in c.lower() for c in df.columns), "wykryto kolumny bio!"
users_raw = pd.read_parquet(DATA_DIR / "users.parquet", columns=["user_key", "city"])
hyd_users = set(users_raw.loc[users_raw["city"] == "Hyderabad", "user_key"])
assert not (df["user_key"].isin(hyd_users) | df["target_user_key"].isin(hyd_users)).any()
print("OK: brak kolumn bio, brak kont z Hyderabadu.")

# Cache wyników (poza gitem): ciężkie obliczenia liczą się raz, więc zmiana stylu
# wykresów nie wymaga ich powtarzania.
# Katalog zależy od sumy kontrolnej v1. Aby przeliczyć od zera, usuń katalog CACHE_DIR.
# (pickle importowany w pierwszej komórce)

CACHE_DIR = Path("../data/interim/h1_notebook") / sha256_file(DATA_DIR / h1_v1.V1_FILE)[:12]


def cached(name, compute):
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    path = CACHE_DIR / f"{name}.pkl"
    if path.exists():
        return pickle.loads(path.read_bytes())
    value = compute()
    path.write_bytes(pickle.dumps(value))
    return value
```

    h1_analysis_dataset.parquet: SHA-256 7d15f84be3d173c8… zgodny z docs/data-contract-v1.md
    h1_analysis_dataset_v1.parquet: SHA-256 fdbc9d3ec8b86b8e… zgodny z docs/data-contract-v1.md
    Wczytano 94,295 obserwacji, 51 kolumn.
    OK: brak kolumn bio, brak kont z Hyderabadu.


## Słownik zmiennych (zbiór danych H1)

Poniższe zestawienie wyjaśnia znaczenie operacyjne oraz sens istnienia w badaniu każdej z kolumn analitycznych przygotowanych w zbiorze `h1_analysis_dataset_v1.parquet` (v1; v0 = `h1_analysis_dataset.parquet`)

### 1. Rekonstrukcja profilu as-of w czasie i analiza wrażliwości (D7, D6)
- **`source_flag_receiver`** (kategorie: `prior_version`, `first_version`, `users_current`): Źródło cech profilu odbiorcy. Wskazuje, czy profil pochodzi ściśle z wersji sprzed dnia decyzji (`prior_version` — brak wycieku danych z przyszłości), z pierwszej zarejestrowanej wersji (`first_version`), czy z tabeli bieżącej (`users_current`). Umożliwia weryfikację odporności (**D7**).
- **`source_flag_sender`** (kategorie: `prior_version`, `first_version`, `users_current`): Analogiczna flaga źródła profilu dla nadawcy swipe'a (**D7**).
- **`both_prior_version`** (0/1): Binarna flaga oznaczająca, że cechy profilu **obu** stron pochodzą ściśle ze stanu sprzed dnia decyzji. Służy jako filtr w najbardziej restrykcyjnym scenariuszu analizy wrażliwości (**D7**).
- **`sender_total_swipes`** (int): Łączna liczba swipe'ów wykonanych przez danego nadawcę. Pozwala kontrolować intensywność korzystania z aplikacji.
- **`sender_right_rate`** (float $[0, 1]$): Odsetek prawych swipe'ów nadawcy. Mierzy indywidualny poziom selektywności użytkownika (od osób bardzo wybrednych po klikające bez selekcji).
- **`is_low_activity`** (0/1): Flaga użytkownika o małej aktywności ($< 10$ swipe'ów). Służy w analizie wrażliwości (**D6**) do weryfikacji, czy incydentalni użytkownicy nie zniekształcają wyników.
- **`is_extreme_user`** (0/1): Flaga użytkownika o skrajnym zachowaniu ($0\%$ lub $100\%$ prawych swipe'ów — potencjalne boty lub użytkownicy nieselektywni). Używana do testu odporności w analizie wrażliwości (**D6**).

### 2. Kontrola demograficzna: Płeć (D8)
- **`sex_sender`** (kategorie: `F`, `M`, `O`): Płeć nadawcy swipe'a (zgodnie z **D8** płeć `O` stanowi odrębną kategorię). Podstawowa zmienna demograficzna.
- **`sex_receiver`** (kategorie: `F`, `M`, `O`): Płeć odbiorcy swipe'a.
- **`same_sex`** (0/1): Flaga tej samej płci nadawcy i odbiorcy. Kluczowa zmienna zakłócająca — preferencje dotyczące płci współlokatora (np. kobiety poszukujące wyłącznie współlokatorek) są jednym z najsilniejszych filtrów wstępnych na rynku najmu.
- **`sex_pair`** (kategorie: np. `F-F`, `M-M`, `F-M`, `M-F` itp.): Kategoryczny typ relacji płciowej w parze. Pozwala na pełną kontrolę interakcji płciowych w eksploracji i tabelach krzyżowych.

### 3. Blok Wieku (konkurencyjny wymiar demograficzny, D9)
- **`age_band_sender`** (kategorie: `18-20`, `21-23`, `24-26`, `27+`): Pasmo wieku nadawcy (po złączeniu pasm $27+$ wg **D9**).
- **`age_band_receiver`** (kategorie): Pasmo wieku odbiorcy (po złączeniu pasm $27+$ wg **D9**).
- **`same_band`** (0/1): Flaga tożsamości pasma wieku obu użytkowników. Podstawowa miara homofilii wiekowej — testuje, czy użytkownicy preferują osoby na dokładnie tym samym etapie życia.
- **`age_band_diff`** (int): Kierunkowa różnica rang pasm wieku ($\text{odbiorca} - \text{nadawca}$). To jest **kierunek, nie podobieństwo wieku**: wartość 0 oznacza to samo pasmo, a znak mówi tylko, czy odbiorca jest starszy czy młodszy. Nadawca z pasma 18-20 nie może mieć wartości ujemnych (65% profili to 18-20).
- **`age_band_diff_abs`** (int): Bezwzględna różnica rang pasm wieku ($|\text{diff}|$). Mierzy odległość pokoleniową między użytkownikami niezależnie od kierunku.

### 4. Kontrola geograficzna: Miasto (D10)
- **`city_sender`** (str): Miasto zadeklarowane przez nadawcę (po wykluczeniu kont z Hyderabadu wg **D10**).
- **`city_receiver`** (str): Miasto zadeklarowane przez odbiorcę (po wykluczeniu kont z Hyderabadu wg **D10**).
- **`same_city`** (kategorie: `same`, `different`, `unknown`): Kategoryczna zgodność lokalizacji nadawcy i odbiorcy.
- **`city_same`** (0/1): Binarna zmienna dummy oznaczająca, że nadawca i odbiorca deklarują to samo znane miasto. Używana w regresji logistycznej do wychwycenia premii za wspólne miasto.
- **`city_diff`** (0/1): Binarna zmienna dummy oznaczająca, że nadawca i odbiorca deklarują różne znane miasta. Używana w regresji logistycznej do kontroli kosztu poszukiwania lokalu w innym mieście.

### 5. Blok Stylu Życia (główny badany wymiar hipotezy H1, D12, D13)
- **`lifestyle_agreed_count`** (int): Liczba cech stylu życia, w których obie strony mają identyczną deklarację (po uzupełnieniu braków tagami wg **D13**). Licznik zgodności nawyków (czystość, hałas, palenie, alkohol, rytm dnia, praca zdalna).
- **`lifestyle_known_count`** (int): Liczba cech stylu życia zadeklarowanych przez obie osoby. Stanowi mianownik wskaźnika zgodności i zabezpiecza przed zniekształceniem estymacji przez brak danych.
- **`lifestyle_agree_ratio`** (float $[0, 1]$): Syntetyczny wskaźnik zgodności codziennych nawyków ($\frac{\text{lifestyle\_agreed\_count}}{\text{lifestyle\_known\_count}}$). Główny skalar mierzący kompatybilność współlokatorską w hipotezie H1.
- **`lifestyle_shared_tags_n`** (int): Liczba wspólnych tagów tożsamościowych związanych ze stylem życia. Mierzy afirmatywne podobieństwo deklaracji.
- **`lifestyle_tag_conflict`** (0/1): Binarna flaga bezpośredniego konfliktu kierunkowego na kluczowych nawykach (np. palący vs niepalący, głośny vs cichy, ranny ptaszek vs nocny marek). W odróżnieniu od ogólnej zgodności wychwytuje tzw. *deal-breakery*, które mogą natychmiastowo dyskwalifikować drugą osobę.

### 6. Blok Zainteresowań i Hobby (konkurencyjny wymiar behawioralny, D12, D13)
- **`interests_jaccard`** (float $[0, 1]$): Indeks podobieństwa Jaccarda ($\frac{|A \cap B|}{|A \cup B|}$) liczony wyłącznie na czystych zainteresowaniach (po usunięciu tagów stylu życia wg **D12/D13**). Główny znormalizowany wskaźnik zbieżności pasji i tematów do rozmowy w konkurencyjnym bloku H1.
- **`interests_shared_n`** (int): Bezwzględna liczba wspólnych zainteresowań ($|A \cap B|$). Mierzy wolumen wspólnych pasji (pozwala odróżnić parę o 3 wspólnych hobby od pary o 1 wspólnym hobby przy identycznym indeksie Jaccarda).
- **`interests_count_sender`** (int): Liczba zainteresowań zadeklarowanych przez nadawcę. Wskaźnik zaangażowania profilowego i ekspresji nadawcy.
- **`interests_count_receiver`** (int): Liczba zainteresowań zadeklarowanych przez odbiorcę. Wskaźnik bogactwa profilu odbiorcy (widoczny na pierwszej karcie).
- **`interests_count_diff`** (int): Kierunkowa różnica liczby zainteresowań ($\text{odbiorca} - \text{nadawca}$). Mierzy asymetrię ekspresji hobby.
- **`interests_count_diff_abs`** (int): Bezwzględna różnica liczby zainteresowań. Kontroluje dysproporcję w nakładzie pracy i stopniu wypełnienia profilu między stronami.


### 7. Kolumny dodane w audycie 2026-11-08 (Z6, Z7)
- **`interests_idf_jaccard`** (float $[0, 1]$): Jaccard ważony IDF, waga tagu $\log(N/\text{df})$, $N$ = użytkownicy bez Hyderabadu, df liczone na bieżących, oczyszczonych tagach hobby. Wspólny rzadki tag liczy się bardziej niż popularny.
- **`raw_tags_n_sender`, `raw_tags_n_receiver`** (int): surowa liczba tagów profilu przed deduplikacją i podziałem na kategorie (maks. 9 w aplikacji).
- **`interests_at_cap`** (0/1): 1, gdy profil którejkolwiek strony ma 9 surowych tagów (sufit). Kontrola Z6c.
- **`interests_set_sender`, `interests_set_receiver`** (lista): kanoniczne tagi hobby po stronie swipe'a (kategorie, nie tekst użytkownika); służą baseline'owi permutacyjnemu.
- **`lsf_<pole>`** (`agree` / `disagree` / `one_missing` / `both_missing`): status pary w każdym z 7 pól strukturalnych stylu życia (po uzupełnieniu tagami, D13).
- **`smoking_direction`**: kierunkowy status palenia. Założenie bez codebooka (D14): kod `N` = niepalący, pozostałe kody (`V`, `O`, `Y`) = użytkownik.

## 2. Lejek próby (Z8)

Jeden lejek od wszystkich swipe'ów do próby modelu głównego. Trzy liczby, które wcześniej się różniły, mają tu jedno wyjaśnienie:
- **93 717** to próba H2/H3a: znane pasma wieku obu stron;
- **92 754** to próba H1: dodatkowo co najmniej jedno pole stylu życia znane u obu stron (wskaźnik zgodności nie istnieje bez niego);
- **93 330** w poprzednim lejku tego notebooka powstało przez błąd: krok „kompletne obserwacje” sprawdzał `same_band`, które **nigdy nie jest NaN** (brak pasma daje 0, a nie NaN),
  więc odfiltrował tylko wiersze bez wskaźnika zgodności. Model i tak odrzucał wiersze bez pasma przez `age_band_diff`, stąd 92 754.


```python
swipes_raw = pd.read_parquet(
    DATA_DIR / "swipes.parquet", columns=["target_type", "target_user_key"]
)
n_all = len(swipes_raw)
n_profile = int(
    ((swipes_raw["target_type"] == "profile") & swipes_raw["target_user_key"].notna()).sum()
)
del swipes_raw

funnel = h1_audit.sample_funnel(df, n_all_swipes=n_all, n_profile_swipes=n_profile)
display(funnel)

print("Rozkład źródeł wersji profilu as-of (D7) dla odbiorcy:")
print(df["source_flag_receiver"].value_counts(normalize=True).apply(lambda p: f"{p:.1%}"))
print(
    "\nUdział swipe'ów, w których profil którejkolwiek strony ma 9 surowych tagów (sufit):",
    f"{df['interests_at_cap'].mean():.1%}",
)
print(
    "Maks. liczba tagów hobby po oczyszczeniu: nadawca",
    int(df["interests_count_sender"].max()),
    "| odbiorca",
    int(df["interests_count_receiver"].max()),
    "(sufit 9 po oczyszczeniu prawie nie występuje)",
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
      <th>step</th>
      <th>swipes</th>
      <th>dropped</th>
      <th>right</th>
      <th>senders</th>
      <th>receivers</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>0</th>
      <td>wszystkie swipe'y</td>
      <td>116414</td>
      <td>NaN</td>
      <td>NaN</td>
      <td>NaN</td>
      <td>NaN</td>
    </tr>
    <tr>
      <th>1</th>
      <td>swipe'y na profile</td>
      <td>95144</td>
      <td>21270.0000</td>
      <td>NaN</td>
      <td>NaN</td>
      <td>NaN</td>
    </tr>
    <tr>
      <th>2</th>
      <td>po wykluczeniu Hyderabadu (D10)</td>
      <td>94295</td>
      <td>849.0000</td>
      <td>19363.0000</td>
      <td>1544.0000</td>
      <td>1363.0000</td>
    </tr>
    <tr>
      <th>3</th>
      <td>+ znane pasma wieku obu stron (= H2/H3a)</td>
      <td>93717</td>
      <td>578.0000</td>
      <td>19325.0000</td>
      <td>1538.0000</td>
      <td>1359.0000</td>
    </tr>
    <tr>
      <th>4</th>
      <td>+ &gt;= 1 pole stylu zycia znane u obu (= H1, mod...</td>
      <td>92754</td>
      <td>963.0000</td>
      <td>19208.0000</td>
      <td>1525.0000</td>
      <td>1354.0000</td>
    </tr>
  </tbody>
</table>
</div>


    Rozkład źródeł wersji profilu as-of (D7) dla odbiorcy:
    source_flag_receiver
    prior_version    93.4%
    first_version     5.8%
    users_current     0.7%
    Name: proportion, dtype: str

    Udział swipe'ów, w których profil którejkolwiek strony ma 9 surowych tagów (sufit): 82.9%
    Maks. liczba tagów hobby po oczyszczeniu: nadawca 8 | odbiorca 8 (sufit 9 po oczyszczeniu prawie nie występuje)


## 3. Eksploracja: wskaźniki akceptacji wg stylu życia, wieku i zainteresowań

Odsetek prawych swipe'ów w grupach, z przedziałami z **bootstrapu klastrowanego po nadawcach** (opis, bez kontroli innych zmiennych).
Tercyle zgodności stylu życia liczone są **tylko na wierszach ze znanym polem**; wiersze bez żadnego wspólnie znanego pola to osobna kategoria
„brak danych” (poprzednio `fillna(0)` mieszało je z niską zgodnością). Uwaga: `cleanliness` i `noise_level` mają ok. 1% braków i mogą być
wartościami domyślnymi (P6), więc ich „zgodność” bywa sztucznie zawyżona.


```python
tbl_conflict = cached(
    "tbl_conflict",
    lambda: h1.cluster_bootstrap_rate_table(df, "lifestyle_tag_conflict", n_boot=N_BOOT, seed=SEED),
)
tbl_conflict["kategoria"] = tbl_conflict["kategoria"].map(
    {0: "Brak konfliktu (0)", 1: "Konflikt (1)"}
)

df["agree_tercyle"] = h1.lifestyle_agree_groups(df)
tbl_agree = cached(
    "tbl_agree",
    lambda: h1.cluster_bootstrap_rate_table(df, "agree_tercyle", n_boot=N_BOOT, seed=SEED),
)
order = list(df["agree_tercyle"].cat.categories)
tbl_agree = tbl_agree.set_index("kategoria").loc[order].reset_index()

df["jaccard_group"] = pd.qcut(
    df["interests_jaccard"],
    q=[0, 0.75, 1.0],
    labels=["Niski / brak Jaccarda", "Wysoki Jaccard (> 0.125)"],
)
tbl_jaccard = cached(
    "tbl_jaccard",
    lambda: h1.cluster_bootstrap_rate_table(df, "jaccard_group", n_boot=N_BOOT, seed=SEED),
)

tbl_age = cached(
    "tbl_age", lambda: h1.cluster_bootstrap_rate_table(df, "same_band", n_boot=N_BOOT, seed=SEED)
)
tbl_age["kategoria"] = tbl_age["kategoria"].map({0.0: "Różne pasmo (0)", 1.0: "To samo pasmo (1)"})

cols = ["kategoria", "n_swipe", "odsetek_prawych", "ci_low_boot", "ci_high_boot"]
for title, t in [
    ("konfliktu stylu życia", tbl_conflict),
    ("zgodności pól stylu życia (tercyle + brak danych)", tbl_agree),
    ("podobieństwa zainteresowań", tbl_jaccard),
    ("zgodności pasma wieku", tbl_age),
]:
    print(f"--- Odsetek prawych swipe'ów wg {title} ---")
    display(t[cols])
```

    --- Odsetek prawych swipe'ów wg konfliktu stylu życia ---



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
      <th>kategoria</th>
      <th>n_swipe</th>
      <th>odsetek_prawych</th>
      <th>ci_low_boot</th>
      <th>ci_high_boot</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>0</th>
      <td>Brak konfliktu (0)</td>
      <td>45439</td>
      <td>0.2072</td>
      <td>0.1821</td>
      <td>0.2311</td>
    </tr>
    <tr>
      <th>1</th>
      <td>Konflikt (1)</td>
      <td>48856</td>
      <td>0.2037</td>
      <td>0.1786</td>
      <td>0.2292</td>
    </tr>
  </tbody>
</table>
</div>


    --- Odsetek prawych swipe'ów wg zgodności pól stylu życia (tercyle + brak danych) ---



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
      <th>kategoria</th>
      <th>n_swipe</th>
      <th>odsetek_prawych</th>
      <th>ci_low_boot</th>
      <th>ci_high_boot</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>0</th>
      <td>Niski (-0.00-0.33]</td>
      <td>39707</td>
      <td>0.2016</td>
      <td>0.1754</td>
      <td>0.2284</td>
    </tr>
    <tr>
      <th>1</th>
      <td>Średni (0.33-0.50]</td>
      <td>22998</td>
      <td>0.1993</td>
      <td>0.1745</td>
      <td>0.2232</td>
    </tr>
    <tr>
      <th>2</th>
      <td>Wysoki (0.50-1.00]</td>
      <td>30625</td>
      <td>0.2174</td>
      <td>0.1912</td>
      <td>0.2446</td>
    </tr>
    <tr>
      <th>3</th>
      <td>brak danych</td>
      <td>965</td>
      <td>0.1212</td>
      <td>0.0561</td>
      <td>0.2076</td>
    </tr>
  </tbody>
</table>
</div>


    --- Odsetek prawych swipe'ów wg podobieństwa zainteresowań ---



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
      <th>kategoria</th>
      <th>n_swipe</th>
      <th>odsetek_prawych</th>
      <th>ci_low_boot</th>
      <th>ci_high_boot</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>0</th>
      <td>Niski / brak Jaccarda</td>
      <td>72036</td>
      <td>0.2018</td>
      <td>0.1765</td>
      <td>0.2266</td>
    </tr>
    <tr>
      <th>1</th>
      <td>Wysoki Jaccard (&gt; 0.125)</td>
      <td>22259</td>
      <td>0.2168</td>
      <td>0.1915</td>
      <td>0.2424</td>
    </tr>
  </tbody>
</table>
</div>


    --- Odsetek prawych swipe'ów wg zgodności pasma wieku ---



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
      <th>kategoria</th>
      <th>n_swipe</th>
      <th>odsetek_prawych</th>
      <th>ci_low_boot</th>
      <th>ci_high_boot</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>0</th>
      <td>Różne pasmo (0)</td>
      <td>49086</td>
      <td>0.1983</td>
      <td>0.1666</td>
      <td>0.2276</td>
    </tr>
    <tr>
      <th>1</th>
      <td>To samo pasmo (1)</td>
      <td>45209</td>
      <td>0.2129</td>
      <td>0.1877</td>
      <td>0.2372</td>
    </tr>
  </tbody>
</table>
</div>



```python
fig, axes = plt.subplots(1, 4, figsize=(16, 3.8), sharey=True)
panels = [
    (axes[0], tbl_conflict, "Styl życia (konflikt)", [BLUE, CORAL]),
    (axes[1], tbl_agree, "Styl życia (zgodność pól)", [BLUE, PURPLE, GRAY, HAIR][: len(tbl_agree)]),
    (axes[2], tbl_jaccard, "Zainteresowania (Jaccard)", [GRAY, PURPLE]),
    (axes[3], tbl_age, "Wiek (to samo pasmo)", [GRAY, BLUE]),
]
for ax, t, title, colors in panels:
    y = t["odsetek_prawych"].to_numpy()
    ax.bar(range(len(t)), y, color=colors, width=0.55)
    ax.errorbar(
        range(len(t)),
        y,
        yerr=[y - t["ci_low_boot"], t["ci_high_boot"] - y],
        fmt="none",
        color=GRAY,
        capsize=4,
        lw=1.5,
    )
    ax.set_xticks(range(len(t)))
    ax.set_xticklabels(
        [k.split(" (")[0] if len(k) > 22 else k for k in t["kategoria"]], rotation=20, ha="right"
    )
    ax.set_title(title)
    ax.set_ylim(0, 0.3)
    ax.grid(axis="y", alpha=0.3)
axes[0].set_ylabel("P(prawy swipe)")
plt.tight_layout()
plt.show()
```



![png](h1-hypothesis-rendered_files/h1-hypothesis-rendered_9_0.png)



## 4. Wiek: kierunek, nie podobieństwo (Z3)

`age_band_diff` (odbiorca − nadawca) mówi o **kierunku**; poprzedni wniosek („preferencja podobnego wieku”) mylił go z podobieństwem. Sprawdzamy wprost, czy odbiorca
młodszy o jedno pasmo ma wyższe szanse niż ta sama grupa wiekowa: stawki wewnątrz pasma nadawcy, kontrast z bootstrapu po nadawcach
oraz logit z efektami stałymi pasma nadawcy (SE klastrowane po nadawcy). Pasmo 18-20 nie może mieć młodszych odbiorców, więc nie ma kontrastu.
Komórki z mniej niż 5 nadawcami są tłumione.


```python
age_res = cached("age_res", lambda: h1_audit.age_direction_check(df, n_boot=N_BOOT, seed=SEED))
print(
    "Odsetek prawych swipe'ów: pasmo nadawcy × różnica pasm (odbiorca − nadawca);"
    " NaN = komórka stłumiona (< 5 nadawców)"
)
display(age_res["cells"].pivot(index="age_band_sender", columns="age_band_diff", values="rate"))
print(
    "Kontrast: P(prawy | odbiorca młodszy o 1 pasmo) − P(prawy | to samo pasmo),"
    " wewnątrz pasma nadawcy (95% CI, bootstrap po nadawcach)"
)
display(age_res["contrast"])
print("Logit z FE pasma nadawcy: OR względem tego samego pasma (95% CI, SE klastrowane po nadawcy)")
display(age_res["pooled"])
```

    Odsetek prawych swipe'ów: pasmo nadawcy × różnica pasm (odbiorca − nadawca); NaN = komórka stłumiona (< 5 nadawców)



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
      <th>age_band_diff</th>
      <th>-3</th>
      <th>-2</th>
      <th>-1</th>
      <th>0</th>
      <th>1</th>
      <th>2</th>
      <th>3</th>
    </tr>
    <tr>
      <th>age_band_sender</th>
      <th></th>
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
      <th>18-20</th>
      <td>NaN</td>
      <td>NaN</td>
      <td>NaN</td>
      <td>0.2051</td>
      <td>0.1374</td>
      <td>0.0948</td>
      <td>0.0657</td>
    </tr>
    <tr>
      <th>21-23</th>
      <td>NaN</td>
      <td>NaN</td>
      <td>0.2627</td>
      <td>0.2713</td>
      <td>0.2049</td>
      <td>0.1195</td>
      <td>NaN</td>
    </tr>
    <tr>
      <th>24-26</th>
      <td>NaN</td>
      <td>0.3013</td>
      <td>0.3131</td>
      <td>0.2700</td>
      <td>0.1746</td>
      <td>NaN</td>
      <td>NaN</td>
    </tr>
    <tr>
      <th>27+</th>
      <td>0.2419</td>
      <td>0.2152</td>
      <td>0.2362</td>
      <td>0.2534</td>
      <td>NaN</td>
      <td>NaN</td>
      <td>NaN</td>
    </tr>
  </tbody>
</table>
</div>


    Kontrast: P(prawy | odbiorca młodszy o 1 pasmo) − P(prawy | to samo pasmo), wewnątrz pasma nadawcy (95% CI, bootstrap po nadawcach)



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
      <th>age_band_sender</th>
      <th>n_same</th>
      <th>n_younger</th>
      <th>n_users</th>
      <th>rate_same</th>
      <th>rate_younger</th>
      <th>diff_younger_minus_same</th>
      <th>ci_low</th>
      <th>ci_high</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>0</th>
      <td>21-23</td>
      <td>3981</td>
      <td>12819</td>
      <td>310</td>
      <td>0.2713</td>
      <td>0.2627</td>
      <td>-0.0086</td>
      <td>-0.0318</td>
      <td>0.0136</td>
    </tr>
    <tr>
      <th>1</th>
      <td>24-26</td>
      <td>811</td>
      <td>1763</td>
      <td>135</td>
      <td>0.2700</td>
      <td>0.3131</td>
      <td>0.0431</td>
      <td>0.0042</td>
      <td>0.0849</td>
    </tr>
    <tr>
      <th>2</th>
      <td>27+</td>
      <td>801</td>
      <td>741</td>
      <td>137</td>
      <td>0.2534</td>
      <td>0.2362</td>
      <td>-0.0173</td>
      <td>-0.0643</td>
      <td>0.0334</td>
    </tr>
  </tbody>
</table>
</div>


    Logit z FE pasma nadawcy: OR względem tego samego pasma (95% CI, SE klastrowane po nadawcy)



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
      <th>term</th>
      <th>coef</th>
      <th>se</th>
      <th>or</th>
      <th>ci_low</th>
      <th>ci_high</th>
      <th>p_value</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>0</th>
      <td>younger_by_2plus</td>
      <td>-0.0038</td>
      <td>0.1008</td>
      <td>0.9963</td>
      <td>0.8176</td>
      <td>1.2139</td>
      <td>0.9703</td>
    </tr>
    <tr>
      <th>1</th>
      <td>younger_by_1</td>
      <td>-0.0275</td>
      <td>0.0583</td>
      <td>0.9728</td>
      <td>0.8677</td>
      <td>1.0907</td>
      <td>0.6369</td>
    </tr>
    <tr>
      <th>2</th>
      <td>older_by_1</td>
      <td>-0.4765</td>
      <td>0.0476</td>
      <td>0.6210</td>
      <td>0.5656</td>
      <td>0.6817</td>
      <td>0.0000</td>
    </tr>
    <tr>
      <th>3</th>
      <td>older_by_2plus</td>
      <td>-1.0378</td>
      <td>0.0983</td>
      <td>0.3542</td>
      <td>0.2921</td>
      <td>0.4295</td>
      <td>0.0000</td>
    </tr>
  </tbody>
</table>
</div>


## 5. Zainteresowania: IDF-Jaccard i baseline losowych par (Z6)

Czy wspólne hobby u prawych swipe'ów to więcej niż przypadek? Baseline: zbiory hobby odbiorców tasowane między swipe'ami **w obrębie równej liczby tagów**
(zachowana liczba tagów i rozkład tagów, zerwana zgodność nadawca–odbiorca). Porównujemy średni Jaccard prawych i lewych swipe'ów z rozkładem z permutacji.
Dla wartości obserwowanych podajemy CI z bootstrapu po nadawcach. **Uwaga:** p z permutacji traktuje swipe'y jako wymienne i nie uwzględnia klastrowania po użytkownikach,
więc jest zbyt optymistyczne; rozstrzyga CI klastrowane. Wariant IDF używa tych samych wag co kolumna `interests_idf_jaccard`.


```python
v1_kwargs, _ = h1_v1.v1_inputs(DOCS_DIR, DOCS_DIR / "tag-validation")
idf_w, idf_unseen = h1_v1.user_idf(DATA_DIR, DOCS_DIR, **v1_kwargs)  # wagi IDF słownika v1
# spójność: kolumna datasetu = jaccard ważony wagami z users (próbka)
chk = df.sample(2000, random_state=SEED)
recomputed = [
    weighted_jaccard(s, r, idf_w, idf_unseen)
    for s, r in zip(chk["interests_set_sender"], chk["interests_set_receiver"], strict=True)
]
assert np.allclose(recomputed, chk["interests_idf_jaccard"], atol=1e-6)

perm_plain = cached(
    "perm_plain", lambda: h1_audit.interests_permutation_baseline(df, n_perm=N_PERM, seed=SEED)
)
perm_idf = cached(
    "perm_idf",
    lambda: h1_audit.interests_permutation_baseline(
        df, n_perm=N_PERM, seed=SEED, weights=idf_w, default_weight=idf_unseen
    ),
)
for name, res in [("zwykły Jaccard", perm_plain), ("IDF-Jaccard", perm_idf)]:
    print(
        f"--- {name}: prawe vs lewe swipe'y, obserwowane vs permutacje"
        f" (n = {res['n_swipes']:,}) ---"
    )
    display(res["summary"].round(4))
print(
    "p_two_sided = 1/(N_PERM+1) = minimum rozdzielczości testu"
    " przy 500 permutacjach; nie jest to p = 0."
)
```

    --- zwykły Jaccard: prawe vs lewe swipe'y, obserwowane vs permutacje (n = 94,295) ---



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
      <th>group</th>
      <th>observed</th>
      <th>obs_ci_low</th>
      <th>obs_ci_high</th>
      <th>perm_mean</th>
      <th>perm_lo</th>
      <th>perm_hi</th>
      <th>p_two_sided</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>0</th>
      <td>right</td>
      <td>0.0667</td>
      <td>0.0605</td>
      <td>0.0722</td>
      <td>0.0622</td>
      <td>0.0607</td>
      <td>0.0638</td>
      <td>NaN</td>
    </tr>
    <tr>
      <th>1</th>
      <td>left</td>
      <td>0.0618</td>
      <td>0.0585</td>
      <td>0.0649</td>
      <td>0.0619</td>
      <td>0.0612</td>
      <td>0.0628</td>
      <td>NaN</td>
    </tr>
    <tr>
      <th>2</th>
      <td>right_minus_left</td>
      <td>0.0049</td>
      <td>-0.0011</td>
      <td>0.0108</td>
      <td>0.0003</td>
      <td>-0.0016</td>
      <td>0.0020</td>
      <td>0.0020</td>
    </tr>
  </tbody>
</table>
</div>


    --- IDF-Jaccard: prawe vs lewe swipe'y, obserwowane vs permutacje (n = 94,295) ---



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
      <th>group</th>
      <th>observed</th>
      <th>obs_ci_low</th>
      <th>obs_ci_high</th>
      <th>perm_mean</th>
      <th>perm_lo</th>
      <th>perm_hi</th>
      <th>p_two_sided</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>0</th>
      <td>right</td>
      <td>0.0579</td>
      <td>0.0526</td>
      <td>0.0625</td>
      <td>0.0538</td>
      <td>0.0523</td>
      <td>0.0552</td>
      <td>NaN</td>
    </tr>
    <tr>
      <th>1</th>
      <td>left</td>
      <td>0.0537</td>
      <td>0.0508</td>
      <td>0.0563</td>
      <td>0.0538</td>
      <td>0.0531</td>
      <td>0.0546</td>
      <td>NaN</td>
    </tr>
    <tr>
      <th>2</th>
      <td>right_minus_left</td>
      <td>0.0042</td>
      <td>-0.0009</td>
      <td>0.0094</td>
      <td>-0.0000</td>
      <td>-0.0017</td>
      <td>0.0016</td>
      <td>0.0020</td>
    </tr>
  </tbody>
</table>
</div>


    p_two_sided = 1/(N_PERM+1) = minimum rozdzielczości testu przy 500 permutacjach; nie jest to p = 0.



```python
fig, axes = plt.subplots(1, 2, figsize=(11, 3.5))
for ax, (name, res) in zip(axes, [("Jaccard", perm_plain), ("IDF-Jaccard", perm_idf)], strict=True):
    ax.hist(
        res["perm_diff"],
        bins=30,
        color=GRAY,
        alpha=0.7,
        edgecolor=HAIR,
        label="permutacje (baseline)",
    )
    obs = res["summary"].set_index("group").loc["right_minus_left"]
    ax.axvline(
        obs["observed"],
        color=PURPLE_INK,
        lw=2.5,
        ls="--",
        label=f"obserwowane ({obs['observed']:.4f})",
    )
    ax.axvspan(
        obs["obs_ci_low"],
        obs["obs_ci_high"],
        color=PURPLE,
        alpha=0.15,
        label="95% CI obserwowanego (nadawcy)",
    )
    ax.set_title(f"{name}: prawe − lewe")
    ax.set_xlabel("różnica średnich")
    ax.legend(frameon=True, fontsize=8)
    ax.grid(axis="x", alpha=0.3)
plt.tight_layout()
plt.show()
```



![png](h1-hypothesis-rendered_files/h1-hypothesis-rendered_14_0.png)



## 6. Główny wynik: trzy bloki, identyczne kontrole (Z1, Z2, Z4)

### 6.1 Odtworzenie liczb sprzed zmian (v0)

Zanim policzymy cokolwiek na v1, odtwarzamy **v0** (mapowanie agenta) i sprawdzamy zgodność z `docs/h1/audit-fixes-2026-11-08.md`: n = 92 754, średni ΔLL po 6 kolejnościach: wiek 533,19; zainteresowania 13,93; styl życia 42,51 (publikowane z dokładnością do 2 miejsc, więc porównujemy po zaokrągleniu). Dodatkowo `spec_old` na v0 musi dać liczby sprzed audytu: ΔLL stylu życia 41,38, ΔLL wieku+zainteresowań 739,14, CV AUC (null 0,500; styl życia 0,519; wiek+zainteresowania 0,581; pełny 0,584).


```python
df_v0 = h1.load_h1_data(DATA_DIR)  # kontrakt v0, tylko do odtworzenia; nie jest nadpisywany
res_v0 = h1.fit_h1_logit_models(df_v0)
inc_v0 = h1_audit.block_increments_from_fit(res_v0).set_index("block")
published_v0 = {"age": 533.19, "interests": 13.93, "lifestyle": 42.51}
repro_v0 = pd.DataFrame(
    {
        "audyt 2026-11-08": [92754, *published_v0.values()],
        "odtworzone (v0)": [res_v0["data_len"], *[inc_v0.loc[b, "dll_mean"] for b in published_v0]],
    },
    index=[
        "n głównej próby",
        "ΔLL wiek (średnia)",
        "ΔLL zainteresowania (średnia)",
        "ΔLL styl życia (średnia)",
    ],
)
display(repro_v0.round(3))
assert res_v0["data_len"] == 92754
assert all(round(inc_v0.loc[b, "dll_mean"], 2) == v for b, v in published_v0.items())
print("OK: v0 odtworzony zgodnie z audytem (po zaokrągleniu do 2 miejsc).")

legacy = h1.fit_h1_logit_models(df_v0, h1.LEGACY_SPEC)
cv_legacy = cached(
    "cv_legacy", lambda: h1.grouped_cv_h1(df_v0, n_splits=N_FOLDS, seed=SEED, spec=h1.LEGACY_SPEC)
)
auc_legacy = cv_legacy.groupby("block")["auc"].mean()
repro = pd.DataFrame(
    {
        "wartość sprzed audytu": [92754, 41.38, 739.14, 0.500, 0.519, 0.581, 0.584],
        "odtworzona (spec_old, v0)": [
            legacy["data_len"],
            round(legacy["delta_lifestyle_over_interests_ll"], 2),
            round(legacy["delta_interests_over_lifestyle_ll"], 2),
            round(auc_legacy["null"], 3),
            round(auc_legacy["lifestyle"], 3),
            round(auc_legacy["age_interests"], 3),
            round(auc_legacy["full"], 3),
        ],
    },
    index=[
        "n głównej próby",
        "ΔLL styl życia",
        "ΔLL wiek+zainteresowania",
        "CV AUC null",
        "CV AUC styl życia",
        "CV AUC wiek+zainteresowania",
        "CV AUC pełny",
    ],
)
display(repro)
assert (
    repro["wartość sprzed audytu"].astype(float) - repro["odtworzona (spec_old, v0)"].astype(float)
).abs().max() < 1e-3 + 5e-3
print("OK: liczby sprzed audytu odtworzone na v0.")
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
      <th>audyt 2026-11-08</th>
      <th>odtworzone (v0)</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>n głównej próby</th>
      <td>92754.0000</td>
      <td>92754.0000</td>
    </tr>
    <tr>
      <th>ΔLL wiek (średnia)</th>
      <td>533.1900</td>
      <td>533.1890</td>
    </tr>
    <tr>
      <th>ΔLL zainteresowania (średnia)</th>
      <td>13.9300</td>
      <td>13.9260</td>
    </tr>
    <tr>
      <th>ΔLL styl życia (średnia)</th>
      <td>42.5100</td>
      <td>42.5090</td>
    </tr>
  </tbody>
</table>
</div>


    OK: v0 odtworzony zgodnie z audytem (po zaokrągleniu do 2 miejsc).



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
      <th>wartość sprzed audytu</th>
      <th>odtworzona (spec_old, v0)</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>n głównej próby</th>
      <td>92754.0000</td>
      <td>92754.0000</td>
    </tr>
    <tr>
      <th>ΔLL styl życia</th>
      <td>41.3800</td>
      <td>41.3800</td>
    </tr>
    <tr>
      <th>ΔLL wiek+zainteresowania</th>
      <td>739.1400</td>
      <td>739.1400</td>
    </tr>
    <tr>
      <th>CV AUC null</th>
      <td>0.5000</td>
      <td>0.5000</td>
    </tr>
    <tr>
      <th>CV AUC styl życia</th>
      <td>0.5190</td>
      <td>0.5190</td>
    </tr>
    <tr>
      <th>CV AUC wiek+zainteresowania</th>
      <td>0.5810</td>
      <td>0.5810</td>
    </tr>
    <tr>
      <th>CV AUC pełny</th>
      <td>0.5840</td>
      <td>0.5840</td>
    </tr>
  </tbody>
</table>
</div>


    OK: liczby sprzed audytu odtworzone na v0.


### 6.2 Model po audycie: te same kontrole we wszystkich modelach

Modele: `controls` (same kontrole), trzy bloki osobno, trzy pary, pełny. Tabela `summary` pokazuje liczbę zmiennych: każdy model zawiera te same kontrole
(Z1; poprzednio `lifestyle` nie miał kontroli płci ani wieku). Współczynniki `sex_<para>` z mniej niż 5 użytkownikami są tłumione.


```python
h1_res = h1.fit_h1_logit_models(df)
print(f"n = {h1_res['data_len']:,}; kontrole w każdym modelu: {h1_res['control_names']}")
display(h1_res["summary"])
counts = h1_audit.sex_pair_user_counts(df)
or_tbl = h1_audit.mask_small_cells(
    h1_res["odds_ratios"][["zmienna", "coef", "se", "or", "ci_low", "ci_high", "p_value"]], counts
)
print("Ilorazy szans w modelu pełnym (SE klastrowane dwustronnie)")
display(or_tbl.round(3))
```

    n = 92,754; kontrole w każdym modelu: ['sex_F_M', 'sex_F_O', 'sex_M_F', 'sex_M_M', 'sex_M_O', 'sex_O_F', 'sex_O_M', 'sex_O_O', 'city_same', 'city_diff']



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
      <th>model</th>
      <th>n_vars</th>
      <th>llf</th>
      <th>aic</th>
      <th>bic</th>
      <th>pseudo_r2</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>0</th>
      <td>null</td>
      <td>0</td>
      <td>-47310.9738</td>
      <td>94623.9477</td>
      <td>94633.3854</td>
      <td>0.0000</td>
    </tr>
    <tr>
      <th>1</th>
      <td>controls</td>
      <td>10</td>
      <td>-45511.8815</td>
      <td>91045.7631</td>
      <td>91149.5778</td>
      <td>0.0380</td>
    </tr>
    <tr>
      <th>2</th>
      <td>age</td>
      <td>13</td>
      <td>-44973.6609</td>
      <td>89975.3217</td>
      <td>90107.4496</td>
      <td>0.0494</td>
    </tr>
    <tr>
      <th>3</th>
      <td>interests</td>
      <td>13</td>
      <td>-45488.5196</td>
      <td>91005.0392</td>
      <td>91137.1671</td>
      <td>0.0385</td>
    </tr>
    <tr>
      <th>4</th>
      <td>lifestyle</td>
      <td>13</td>
      <td>-45476.8687</td>
      <td>90981.7375</td>
      <td>91113.8654</td>
      <td>0.0388</td>
    </tr>
    <tr>
      <th>5</th>
      <td>age_interests</td>
      <td>16</td>
      <td>-44952.7688</td>
      <td>89939.5376</td>
      <td>90099.9786</td>
      <td>0.0498</td>
    </tr>
    <tr>
      <th>6</th>
      <td>age_lifestyle</td>
      <td>16</td>
      <td>-44945.4286</td>
      <td>89924.8573</td>
      <td>90085.2983</td>
      <td>0.0500</td>
    </tr>
    <tr>
      <th>7</th>
      <td>interests_lifestyle</td>
      <td>16</td>
      <td>-45451.9336</td>
      <td>90937.8672</td>
      <td>91098.3082</td>
      <td>0.0393</td>
    </tr>
    <tr>
      <th>8</th>
      <td>full</td>
      <td>19</td>
      <td>-44922.4350</td>
      <td>89884.8700</td>
      <td>90073.6241</td>
      <td>0.0505</td>
    </tr>
  </tbody>
</table>
</div>


    Ilorazy szans w modelu pełnym (SE klastrowane dwustronnie)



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
      <th>zmienna</th>
      <th>coef</th>
      <th>se</th>
      <th>or</th>
      <th>ci_low</th>
      <th>ci_high</th>
      <th>p_value</th>
      <th>suppressed</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>0</th>
      <td>const</td>
      <td>-0.9990</td>
      <td>0.2340</td>
      <td>0.3680</td>
      <td>0.2330</td>
      <td>0.5830</td>
      <td>0.0000</td>
      <td>False</td>
    </tr>
    <tr>
      <th>1</th>
      <td>sex_F_M</td>
      <td>-0.8800</td>
      <td>0.1280</td>
      <td>0.4150</td>
      <td>0.3230</td>
      <td>0.5340</td>
      <td>0.0000</td>
      <td>False</td>
    </tr>
    <tr>
      <th>2</th>
      <td>sex_F_O</td>
      <td>-0.7150</td>
      <td>0.2070</td>
      <td>0.4890</td>
      <td>0.3260</td>
      <td>0.7330</td>
      <td>0.0010</td>
      <td>False</td>
    </tr>
    <tr>
      <th>3</th>
      <td>sex_M_F</td>
      <td>0.5030</td>
      <td>0.1450</td>
      <td>1.6540</td>
      <td>1.2450</td>
      <td>2.1980</td>
      <td>0.0010</td>
      <td>False</td>
    </tr>
    <tr>
      <th>4</th>
      <td>sex_M_M</td>
      <td>0.0720</td>
      <td>0.1520</td>
      <td>1.0740</td>
      <td>0.7980</td>
      <td>1.4460</td>
      <td>0.6370</td>
      <td>False</td>
    </tr>
    <tr>
      <th>5</th>
      <td>sex_M_O</td>
      <td>-0.0900</td>
      <td>0.2150</td>
      <td>0.9140</td>
      <td>0.5990</td>
      <td>1.3940</td>
      <td>0.6770</td>
      <td>False</td>
    </tr>
    <tr>
      <th>6</th>
      <td>sex_O_F</td>
      <td>0.8130</td>
      <td>0.3750</td>
      <td>2.2540</td>
      <td>1.0820</td>
      <td>4.6980</td>
      <td>0.0300</td>
      <td>False</td>
    </tr>
    <tr>
      <th>7</th>
      <td>sex_O_M</td>
      <td>1.2680</td>
      <td>0.4240</td>
      <td>3.5550</td>
      <td>1.5480</td>
      <td>8.1640</td>
      <td>0.0030</td>
      <td>False</td>
    </tr>
    <tr>
      <th>8</th>
      <td>sex_O_O</td>
      <td>1.1170</td>
      <td>0.5650</td>
      <td>3.0560</td>
      <td>1.0090</td>
      <td>9.2560</td>
      <td>0.0480</td>
      <td>False</td>
    </tr>
    <tr>
      <th>9</th>
      <td>city_same</td>
      <td>-0.2320</td>
      <td>0.1790</td>
      <td>0.7930</td>
      <td>0.5580</td>
      <td>1.1260</td>
      <td>0.1950</td>
      <td>False</td>
    </tr>
    <tr>
      <th>10</th>
      <td>city_diff</td>
      <td>-1.0310</td>
      <td>0.3140</td>
      <td>0.3570</td>
      <td>0.1930</td>
      <td>0.6600</td>
      <td>0.0010</td>
      <td>False</td>
    </tr>
    <tr>
      <th>11</th>
      <td>same_band</td>
      <td>-0.2550</td>
      <td>0.1620</td>
      <td>0.7750</td>
      <td>0.5640</td>
      <td>1.0660</td>
      <td>0.1170</td>
      <td>False</td>
    </tr>
    <tr>
      <th>12</th>
      <td>age_band_diff_abs</td>
      <td>-0.2930</td>
      <td>0.0920</td>
      <td>0.7460</td>
      <td>0.6230</td>
      <td>0.8930</td>
      <td>0.0010</td>
      <td>False</td>
    </tr>
    <tr>
      <th>13</th>
      <td>age_band_diff</td>
      <td>-0.2410</td>
      <td>0.0450</td>
      <td>0.7860</td>
      <td>0.7190</td>
      <td>0.8590</td>
      <td>0.0000</td>
      <td>False</td>
    </tr>
    <tr>
      <th>14</th>
      <td>interests_jaccard</td>
      <td>-0.2140</td>
      <td>0.4620</td>
      <td>0.8070</td>
      <td>0.3260</td>
      <td>1.9980</td>
      <td>0.6440</td>
      <td>False</td>
    </tr>
    <tr>
      <th>15</th>
      <td>interests_shared_n</td>
      <td>0.1230</td>
      <td>0.1230</td>
      <td>1.1310</td>
      <td>0.8880</td>
      <td>1.4400</td>
      <td>0.3200</td>
      <td>False</td>
    </tr>
    <tr>
      <th>16</th>
      <td>interests_count_diff_abs</td>
      <td>0.0260</td>
      <td>0.0190</td>
      <td>1.0260</td>
      <td>0.9890</td>
      <td>1.0650</td>
      <td>0.1760</td>
      <td>False</td>
    </tr>
    <tr>
      <th>17</th>
      <td>lifestyle_agree_ratio</td>
      <td>0.0710</td>
      <td>0.1000</td>
      <td>1.0730</td>
      <td>0.8820</td>
      <td>1.3060</td>
      <td>0.4810</td>
      <td>False</td>
    </tr>
    <tr>
      <th>18</th>
      <td>lifestyle_tag_conflict</td>
      <td>-0.0510</td>
      <td>0.0530</td>
      <td>0.9500</td>
      <td>0.8560</td>
      <td>1.0550</td>
      <td>0.3360</td>
      <td>False</td>
    </tr>
    <tr>
      <th>19</th>
      <td>lifestyle_shared_tags_n</td>
      <td>0.0510</td>
      <td>0.0290</td>
      <td>1.0520</td>
      <td>0.9930</td>
      <td>1.1150</td>
      <td>0.0850</td>
      <td>False</td>
    </tr>
  </tbody>
</table>
</div>


### 6.3 Przyrost każdego z trzech bloków (Z4)

Dla każdego bloku: ΔLL **jako pierwszy** (ponad kontrole), **jako ostatni** (ponad dwa pozostałe) i **średnia po wszystkich 6 kolejnościach** (wartość Shapleya; trzy średnie sumują się do ΔLL pełnego modelu).
Bloki mają po 3 zmienne, ale raportujemy też ΔLL na stopień swobody i ΔAIC (ujemny = blok się opłaca). Wiersz `age+interests` to porównanie z karty (styl życia vs wiek+zainteresowania).


```python
inc = h1_audit.block_increments_from_fit(h1_res)
display(inc.set_index("block").round(2))

fig, ax = plt.subplots(figsize=(7, 3.2))
b3 = inc.set_index("block").loc[["age", "interests", "lifestyle"]]
ax.barh(["wiek", "zainteresowania", "styl życia"], b3["dll_mean"], color=[BLUE, PURPLE, CORAL])
ax.set_xlabel("średni przyrost ΔLL po 6 kolejnościach")
ax.set_title("Który blok niesie sygnał? (naiwne ΔLL, bez klastrowania)")
ax.grid(axis="x", alpha=0.3)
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
      <th>df</th>
      <th>dll_first</th>
      <th>dll_first_per_df</th>
      <th>daic_first</th>
      <th>dll_last</th>
      <th>dll_last_per_df</th>
      <th>daic_last</th>
      <th>dll_mean</th>
      <th>dll_mean_per_df</th>
      <th>daic_mean</th>
    </tr>
    <tr>
      <th>block</th>
      <th></th>
      <th></th>
      <th></th>
      <th></th>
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
      <th>age</th>
      <td>3</td>
      <td>538.2200</td>
      <td>179.4100</td>
      <td>-1070.4400</td>
      <td>529.5000</td>
      <td>176.5000</td>
      <td>-1053.0000</td>
      <td>533.7700</td>
      <td>177.9200</td>
      <td>-1061.5400</td>
    </tr>
    <tr>
      <th>interests</th>
      <td>3</td>
      <td>23.3600</td>
      <td>7.7900</td>
      <td>-40.7200</td>
      <td>22.9900</td>
      <td>7.6600</td>
      <td>-39.9900</td>
      <td>23.0900</td>
      <td>7.7000</td>
      <td>-40.1800</td>
    </tr>
    <tr>
      <th>lifestyle</th>
      <td>3</td>
      <td>35.0100</td>
      <td>11.6700</td>
      <td>-64.0300</td>
      <td>30.3300</td>
      <td>10.1100</td>
      <td>-54.6700</td>
      <td>32.5900</td>
      <td>10.8600</td>
      <td>-59.1700</td>
    </tr>
    <tr>
      <th>age+interests</th>
      <td>6</td>
      <td>559.1100</td>
      <td>93.1900</td>
      <td>-1106.2300</td>
      <td>554.4300</td>
      <td>92.4100</td>
      <td>-1096.8700</td>
      <td>556.7700</td>
      <td>92.8000</td>
      <td>-1101.5500</td>
    </tr>
  </tbody>
</table>
</div>




![png](h1-hypothesis-rendered_files/h1-hypothesis-rendered_20_1.png)



### 6.4 Kryterium z karty: CI różnicy przyrostów (Z5)

Różnica ΔLL(styl życia) − ΔLL(wiek+zainteresowania) oraz − ΔLL(zainteresowania), − ΔLL(wiek). Bootstrap klastrowy (`N_BOOT` = 1000, stałe ziarno):
raz z losowaniem **nadawców**, raz **odbiorców**; kolumny `*_conservative` to szerszy z dwóch przedziałów.
Definicje „pierwszy/ostatni” dają tę samą różnicę dla `age+interests` (algebraicznie: (L−C) − (AI−C) = (F−AI) − (F−L) = L − AI); średnia po kolejnościach jest jej bliska.
Dodatnia różnica = styl życia ma większy przyrost. H1 jest potwierdzona tylko wtedy, gdy różnica jest dodatnia i CI nie obejmuje zera.


```python
block_df = {"age": 3, "interests": 3, "lifestyle": 3}
tabs, boots = {}, {}
for col in ("user_key", "target_user_key"):
    obs_ll, boot_ll = cached(
        f"boot_{col}",
        lambda col=col: h1_audit.bootstrap_model_loglik(
            df, cluster_col=col, n_boot=N_BOOT, seed=SEED
        ),
    )
    boots[col] = (obs_ll, boot_ll)
    tabs[col] = h1_audit.summarise_block_differences(obs_ll, boot_ll, block_df)
diff_ci = h1_audit.combine_cluster_cis(tabs["user_key"], tabs["target_user_key"])
display(diff_ci.round(2))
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
      <th>definition</th>
      <th>contrast</th>
      <th>estimate</th>
      <th>ci_low_sender</th>
      <th>ci_high_sender</th>
      <th>ci_low_receiver</th>
      <th>ci_high_receiver</th>
      <th>ci_low_conservative</th>
      <th>ci_high_conservative</th>
      <th>wider_is</th>
      <th>excludes_zero_conservative</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>0</th>
      <td>first</td>
      <td>lifestyle - age+interests</td>
      <td>-524.1000</td>
      <td>-905.6200</td>
      <td>-323.4000</td>
      <td>-620.8100</td>
      <td>-439.3000</td>
      <td>-905.6200</td>
      <td>-323.4000</td>
      <td>sender</td>
      <td>True</td>
    </tr>
    <tr>
      <th>1</th>
      <td>first</td>
      <td>lifestyle - interests</td>
      <td>11.6500</td>
      <td>-77.4200</td>
      <td>95.4200</td>
      <td>-14.4900</td>
      <td>38.2800</td>
      <td>-77.4200</td>
      <td>95.4200</td>
      <td>sender</td>
      <td>False</td>
    </tr>
    <tr>
      <th>2</th>
      <td>first</td>
      <td>lifestyle - age</td>
      <td>-503.2100</td>
      <td>-858.2800</td>
      <td>-283.0300</td>
      <td>-597.6600</td>
      <td>-413.7700</td>
      <td>-858.2800</td>
      <td>-283.0300</td>
      <td>sender</td>
      <td>True</td>
    </tr>
    <tr>
      <th>3</th>
      <td>last</td>
      <td>lifestyle - age+interests</td>
      <td>-524.1000</td>
      <td>-905.6200</td>
      <td>-323.4000</td>
      <td>-620.8100</td>
      <td>-439.3000</td>
      <td>-905.6200</td>
      <td>-323.4000</td>
      <td>sender</td>
      <td>True</td>
    </tr>
    <tr>
      <th>4</th>
      <td>last</td>
      <td>lifestyle - interests</td>
      <td>7.3400</td>
      <td>-81.4000</td>
      <td>83.0000</td>
      <td>-16.3200</td>
      <td>31.9900</td>
      <td>-81.4000</td>
      <td>83.0000</td>
      <td>sender</td>
      <td>False</td>
    </tr>
    <tr>
      <th>5</th>
      <td>last</td>
      <td>lifestyle - age</td>
      <td>-499.1600</td>
      <td>-855.8600</td>
      <td>-276.7800</td>
      <td>-593.7800</td>
      <td>-410.9300</td>
      <td>-855.8600</td>
      <td>-276.7800</td>
      <td>sender</td>
      <td>True</td>
    </tr>
    <tr>
      <th>6</th>
      <td>mean</td>
      <td>lifestyle - age+interests</td>
      <td>-524.1900</td>
      <td>-905.7300</td>
      <td>-323.6100</td>
      <td>-620.9300</td>
      <td>-439.2400</td>
      <td>-905.7300</td>
      <td>-323.6100</td>
      <td>sender</td>
      <td>True</td>
    </tr>
    <tr>
      <th>7</th>
      <td>mean</td>
      <td>lifestyle - interests</td>
      <td>9.5000</td>
      <td>-78.1700</td>
      <td>88.9300</td>
      <td>-15.9000</td>
      <td>34.9700</td>
      <td>-78.1700</td>
      <td>88.9300</td>
      <td>sender</td>
      <td>False</td>
    </tr>
    <tr>
      <th>8</th>
      <td>mean</td>
      <td>lifestyle - age</td>
      <td>-501.1900</td>
      <td>-857.1000</td>
      <td>-277.9900</td>
      <td>-594.5900</td>
      <td>-412.4100</td>
      <td>-857.1000</td>
      <td>-277.9900</td>
      <td>sender</td>
      <td>True</td>
    </tr>
  </tbody>
</table>
</div>


### 6.4b Przyrosty bloków z CI i stosunek styl życia / zainteresowania (Z3, Z4; post hoc: walidacja tagów)

Te same losowania bootstrapu (ziarno 42, B = 1000, osobno po nadawcach i po odbiorcach; konserwatywny = szerszy przedział) dają CI dla **ΔLL każdego bloku**
(jako pierwszy / ostatni / średnia po 6 kolejnościach), dla różnic oraz dla **stosunku ΔLL stylu życia do zainteresowań** i udziału bloków w sumie ΔLL.
Przedziały są percentylami rozkładu bootstrapowego (bez korekty obciążenia), więc przyrosty mają przedziały asymetryczne i szerokie (`open-questions.md`, Q15); kryterium H1 opiera się na przedziałach **różnic** przyrostów.


```python
quant = {}
for col, (o, b) in boots.items():
    oq = h1_rebase.quantity_draws(h1_rebase.increment_draws(o))
    bq = h1_rebase.quantity_draws(h1_rebase.increment_draws(b))
    quant[col] = h1_rebase.summarise_quantities(oq, bq)
block_ci = h1_rebase.conservative_ci(quant["user_key"], quant["target_user_key"])
show = block_ci[block_ci["definition"].isin(["mean", "last"])]
display(
    show[["quantity", "definition", "estimate", "ci_low", "ci_high", "wider_is"]]
    .round(3)
    .reset_index(drop=True)
)

# zgodność z przeliczeniem zbiorczym (scripts/h1_rebase_run.py: te same funkcje i ziarno)
ref = pd.read_csv(REBASE_DIR / "blocks_vi.csv")
m = block_ci.merge(ref, on=["quantity", "definition"], suffixes=("", "_ref"))
assert len(m) == len(block_ci)
for c in ("estimate", "ci_low", "ci_high"):
    assert np.allclose(m[c], m[c + "_ref"], rtol=1e-6, atol=1e-6), c
print("OK: CI w notebooku zgodne z reports/h1/rebase/blocks_vi.csv.")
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
      <th>quantity</th>
      <th>definition</th>
      <th>estimate</th>
      <th>ci_low</th>
      <th>ci_high</th>
      <th>wider_is</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>0</th>
      <td>dll: age</td>
      <td>last</td>
      <td>529.4990</td>
      <td>339.4420</td>
      <td>908.1000</td>
      <td>sender</td>
    </tr>
    <tr>
      <th>1</th>
      <td>dll: age</td>
      <td>mean</td>
      <td>533.7720</td>
      <td>341.7790</td>
      <td>915.3870</td>
      <td>sender</td>
    </tr>
    <tr>
      <th>2</th>
      <td>dll: interests</td>
      <td>last</td>
      <td>22.9940</td>
      <td>3.6150</td>
      <td>115.7580</td>
      <td>sender</td>
    </tr>
    <tr>
      <th>3</th>
      <td>dll: interests</td>
      <td>mean</td>
      <td>23.0900</td>
      <td>4.0850</td>
      <td>116.6790</td>
      <td>sender</td>
    </tr>
    <tr>
      <th>4</th>
      <td>dll: lifestyle</td>
      <td>last</td>
      <td>30.3340</td>
      <td>7.6110</td>
      <td>114.1010</td>
      <td>sender</td>
    </tr>
    <tr>
      <th>5</th>
      <td>dll: lifestyle</td>
      <td>mean</td>
      <td>32.5850</td>
      <td>8.8720</td>
      <td>118.3780</td>
      <td>sender</td>
    </tr>
    <tr>
      <th>6</th>
      <td>dll: age+interests</td>
      <td>last</td>
      <td>554.4340</td>
      <td>368.6630</td>
      <td>953.7280</td>
      <td>sender</td>
    </tr>
    <tr>
      <th>7</th>
      <td>dll: age+interests</td>
      <td>mean</td>
      <td>556.7730</td>
      <td>370.3860</td>
      <td>953.4390</td>
      <td>sender</td>
    </tr>
    <tr>
      <th>8</th>
      <td>diff: lifestyle - age+interests</td>
      <td>last</td>
      <td>-524.1000</td>
      <td>-905.6160</td>
      <td>-323.3970</td>
      <td>sender</td>
    </tr>
    <tr>
      <th>9</th>
      <td>diff: lifestyle - interests</td>
      <td>last</td>
      <td>7.3400</td>
      <td>-81.3980</td>
      <td>83.0000</td>
      <td>sender</td>
    </tr>
    <tr>
      <th>10</th>
      <td>diff: lifestyle - age</td>
      <td>last</td>
      <td>-499.1650</td>
      <td>-855.8550</td>
      <td>-276.7770</td>
      <td>sender</td>
    </tr>
    <tr>
      <th>11</th>
      <td>ratio: lifestyle / interests</td>
      <td>last</td>
      <td>1.3190</td>
      <td>0.1840</td>
      <td>13.3800</td>
      <td>sender</td>
    </tr>
    <tr>
      <th>12</th>
      <td>diff: lifestyle - age+interests</td>
      <td>mean</td>
      <td>-524.1880</td>
      <td>-905.7300</td>
      <td>-323.6100</td>
      <td>sender</td>
    </tr>
    <tr>
      <th>13</th>
      <td>diff: lifestyle - interests</td>
      <td>mean</td>
      <td>9.4960</td>
      <td>-78.1700</td>
      <td>88.9280</td>
      <td>sender</td>
    </tr>
    <tr>
      <th>14</th>
      <td>diff: lifestyle - age</td>
      <td>mean</td>
      <td>-501.1860</td>
      <td>-857.1000</td>
      <td>-277.9870</td>
      <td>sender</td>
    </tr>
    <tr>
      <th>15</th>
      <td>ratio: lifestyle / interests</td>
      <td>mean</td>
      <td>1.4110</td>
      <td>0.1750</td>
      <td>13.1750</td>
      <td>sender</td>
    </tr>
    <tr>
      <th>16</th>
      <td>share: age</td>
      <td>mean</td>
      <td>0.9060</td>
      <td>0.7080</td>
      <td>0.9600</td>
      <td>sender</td>
    </tr>
    <tr>
      <th>17</th>
      <td>share: interests</td>
      <td>mean</td>
      <td>0.0390</td>
      <td>0.0060</td>
      <td>0.1920</td>
      <td>sender</td>
    </tr>
    <tr>
      <th>18</th>
      <td>share: lifestyle</td>
      <td>mean</td>
      <td>0.0550</td>
      <td>0.0140</td>
      <td>0.1730</td>
      <td>sender</td>
    </tr>
  </tbody>
</table>
</div>


    OK: CI w notebooku zgodne z reports/h1/rebase/blocks_vi.csv.



```python
d_last = diff_ci[diff_ci["definition"] == "last"].reset_index(drop=True)
fig, ax = plt.subplots(figsize=(8, 3))
yy = np.arange(len(d_last))[::-1]
ax.errorbar(
    d_last["estimate"],
    yy,
    xerr=[
        d_last["estimate"] - d_last["ci_low_conservative"],
        d_last["ci_high_conservative"] - d_last["estimate"],
    ],
    fmt="o",
    color=PURPLE_INK,
    capsize=4,
)
ax.axvline(0, color=GRAY, lw=1)
ax.set_yticks(yy)
ax.set_yticklabels(d_last["contrast"])
ax.set_xlabel("różnica ΔLL (dodatnia = większy przyrost stylu życia); 95% CI konserwatywne")
ax.set_title("Kryterium H1: CI różnicy przyrostów")
ax.grid(axis="x", alpha=0.3)
plt.tight_layout()
plt.show()
```



![png](h1-hypothesis-rendered_files/h1-hypothesis-rendered_25_0.png)



### 6.5 Test na przypadek: tasowanie stylu życia odbiorców (shuffled null baseline)

Losowo tasujemy cechy stylu życia między **odbiorcami** (całymi osobami, z zachowaniem liczby swipe'ów i popularności profilu) i porównujemy ΔLL stylu życia
(ponad kontrole, wiek i zainteresowania) z rozkładem z permutacji. Ten test już uwzględnia strukturę odbiorców, w odróżnieniu od ΔLL na poziomie swipe'ów.


```python
obs_perm, null_lls, perm_p = cached(
    "perm_null", lambda: h1.permutation_null_lifestyle(df, n_perm=N_PERM, seed=SEED)
)
fig, ax = plt.subplots(figsize=(7, 3.5))
ax.hist(
    null_lls, bins=25, color=GRAY, alpha=0.7, edgecolor=HAIR, label="Rozkład zerowy (tasowanie)"
)
ax.axvline(
    obs_perm,
    color=PURPLE_INK,
    lw=2.5,
    linestyle="--",
    label=f"Obserwowany przyrost ({obs_perm:.1f})",
)
ax.set_xlabel("Przyrost Log-Likelihood ze stylu życia (Delta LL)")
ax.set_ylabel("Liczba permutacji")
ax.set_title(f"Test permutacji zerowej dla bloku stylu życia (p = {perm_p:.4f})")
ax.legend(frameon=True)
ax.grid(axis="x", alpha=0.3)
plt.tight_layout()
plt.show()
q025, q975 = np.quantile(null_lls, [0.025, 0.975])
print(
    f"Obserwowany przyrost: {obs_perm:.2f}; z tasowania: {null_lls.mean():.2f}"
    f" (95%: [{q025:.2f}, {q975:.2f}]); p = {perm_p:.4f}"
    f" (min. rozdzielczość {1 / (N_PERM + 1):.4f})"
)
```



![png](h1-hypothesis-rendered_files/h1-hypothesis-rendered_27_0.png)



    Obserwowany przyrost: 30.33; z tasowania: 5.07 (95%: [0.38, 14.73]); p = 0.0020 (min. rozdzielczość 0.0020)


## 7. Styl życia per pole (Z7, analiza drugorzędna i eksploracyjna)

Siedem pól strukturalnych (po uzupełnieniu tagami, D13). Dla każdego: status pary (zgodny / niezgodny / jedna strona brak / obie brak; poziomy rzadsze niż 50 swipe'ów łączone z „jedna strona brak”),
łączny test Walda (SE klastrowane dwustronnie), ΔLL pola jako ostatniego i pierwszego, **korekta Holma na 7 testów**.
Palenie osobno kierunkowo: `N` = niepalący, pozostałe kody = użytkownik (założenie bez codebooka). `cleanliness` i `noise_level` mogą być wartościami domyślnymi (P6) i mają prawie wspólne braki
(te same ok. 1% użytkowników), więc ich indywidualne współczynniki „brak danych” są niestabilne; interpretujemy tylko łączne testy.


```python
field_res = cached("field_res", lambda: h1_audit.per_field_analysis(df))
print(f"n = {field_res['n']:,}")
display(field_res["fields"].round(4))
print("Palenie: kierunek (OR względem zgodnych kodów; SE klastrowane dwustronnie)")
display(field_res["smoking_direction"].round(3))
print(
    "Test symetrii (niepalący→użytkownik = użytkownik→niepalący):"
    f" p = {field_res['smoking_asymmetry_p']:.3f}"
)
```

    n = 92,754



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
      <th>field</th>
      <th>df</th>
      <th>dll_last</th>
      <th>dll_first</th>
      <th>wald_chi2</th>
      <th>p_raw</th>
      <th>possible_default</th>
      <th>p_holm</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>0</th>
      <td>daily_routine</td>
      <td>3</td>
      <td>2.7584</td>
      <td>8.4213</td>
      <td>2.6616</td>
      <td>0.4468</td>
      <td>False</td>
      <td>1.0000</td>
    </tr>
    <tr>
      <th>1</th>
      <td>lifestyle</td>
      <td>3</td>
      <td>5.9115</td>
      <td>24.5936</td>
      <td>1.4987</td>
      <td>0.6826</td>
      <td>False</td>
      <td>1.0000</td>
    </tr>
    <tr>
      <th>2</th>
      <td>work_from_home</td>
      <td>3</td>
      <td>54.6929</td>
      <td>78.9194</td>
      <td>4.0356</td>
      <td>0.2576</td>
      <td>False</td>
      <td>1.0000</td>
    </tr>
    <tr>
      <th>3</th>
      <td>cleanliness</td>
      <td>2</td>
      <td>5.1752</td>
      <td>32.5756</td>
      <td>5.0379</td>
      <td>0.0805</td>
      <td>True</td>
      <td>0.5638</td>
    </tr>
    <tr>
      <th>4</th>
      <td>noise_level</td>
      <td>2</td>
      <td>3.4868</td>
      <td>30.0936</td>
      <td>2.9854</td>
      <td>0.2248</td>
      <td>True</td>
      <td>1.0000</td>
    </tr>
    <tr>
      <th>5</th>
      <td>smoking</td>
      <td>3</td>
      <td>53.1863</td>
      <td>65.0602</td>
      <td>4.5479</td>
      <td>0.2081</td>
      <td>False</td>
      <td>1.0000</td>
    </tr>
    <tr>
      <th>6</th>
      <td>alcohol</td>
      <td>3</td>
      <td>25.9722</td>
      <td>5.0883</td>
      <td>1.8566</td>
      <td>0.6027</td>
      <td>False</td>
      <td>1.0000</td>
    </tr>
  </tbody>
</table>
</div>


    Palenie: kierunek (OR względem zgodnych kodów; SE klastrowane dwustronnie)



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
      <th>level</th>
      <th>or</th>
      <th>ci_low</th>
      <th>ci_high</th>
      <th>p_value</th>
      <th>n</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>0</th>
      <td>both_missing</td>
      <td>0.7320</td>
      <td>0.5160</td>
      <td>1.0380</td>
      <td>0.0800</td>
      <td>6826</td>
    </tr>
    <tr>
      <th>1</th>
      <td>nonsmoker_to_user</td>
      <td>0.8610</td>
      <td>0.7770</td>
      <td>0.9530</td>
      <td>0.0040</td>
      <td>11798</td>
    </tr>
    <tr>
      <th>2</th>
      <td>one_missing</td>
      <td>0.8330</td>
      <td>0.6990</td>
      <td>0.9920</td>
      <td>0.0410</td>
      <td>36712</td>
    </tr>
    <tr>
      <th>3</th>
      <td>user_to_nonsmoker</td>
      <td>0.9340</td>
      <td>0.6800</td>
      <td>1.2840</td>
      <td>0.6750</td>
      <td>10319</td>
    </tr>
    <tr>
      <th>4</th>
      <td>user_vs_other_user</td>
      <td>1.0390</td>
      <td>0.7480</td>
      <td>1.4430</td>
      <td>0.8180</td>
      <td>3155</td>
    </tr>
  </tbody>
</table>
</div>


    Test symetrii (niepalący→użytkownik = użytkownik→niepalący): p = 0.657


## 8. Analizy wrażliwości (Z8)

12 scenariuszy; kolumna `status` mówi, czy scenariusz był zaplanowany przed audytem (D6, D7, G6, karta 3.2), czy dodany po nim.
`delta_ll_lifestyle` = ΔLL stylu życia jako ostatniego bloku; `delta_ll_interests` = ΔLL wieku+zainteresowań jako ostatniego bloku (nazwa historyczna);
`delta_ll_age_last` i `delta_ll_hobby_last` rozbijają go na pojedyncze bloki. W scenariuszu `spec_old` blok wieku zawiera `same_sex`.


```python
sens_df = cached("sens_df", lambda: h1.sensitivity_analysis_h1(df))
display(sens_df.round(3))

fig, ax = plt.subplots(figsize=(10, 4))
x = np.arange(len(sens_df))
w = 0.27
ax.bar(x - w, sens_df["delta_ll_lifestyle"], w, label="styl życia (ostatni)", color=PURPLE)
ax.bar(x, sens_df["delta_ll_age_last"], w, label="wiek (ostatni)", color=BLUE)
ax.bar(x + w, sens_df["delta_ll_hobby_last"], w, label="zainteresowania (ostatni)", color=GRAY)
ax.set_xticks(x)
ax.set_xticklabels(
    [s.split(" (")[0][:34] for s in sens_df["scenariusz"]], rotation=40, ha="right", fontsize=8
)
ax.set_ylabel("ΔLL")
ax.set_title("Wrażliwość: przyrost bloków jako ostatnich")
ax.legend(frameon=True)
ax.grid(axis="y", alpha=0.3)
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
      <th>scenariusz</th>
      <th>status</th>
      <th>n_swipe</th>
      <th>delta_ll_lifestyle</th>
      <th>delta_r2_lifestyle</th>
      <th>delta_ll_interests</th>
      <th>delta_r2_interests</th>
      <th>delta_ll_age_last</th>
      <th>delta_ll_hobby_last</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>0</th>
      <td>main (as-of D7, brak Hyderabadu D10)</td>
      <td>pre-rejestrowana</td>
      <td>92754</td>
      <td>30.3340</td>
      <td>0.0010</td>
      <td>554.4340</td>
      <td>0.0120</td>
      <td>529.4990</td>
      <td>22.9940</td>
    </tr>
    <tr>
      <th>1</th>
      <td>tylko prior_version (D7)</td>
      <td>pre-rejestrowana</td>
      <td>86653</td>
      <td>22.1160</td>
      <td>0.0010</td>
      <td>524.4910</td>
      <td>0.0120</td>
      <td>500.4770</td>
      <td>23.2260</td>
    </tr>
    <tr>
      <th>2</th>
      <td>oba prior_version (D7)</td>
      <td>pre-rejestrowana</td>
      <td>46863</td>
      <td>35.7430</td>
      <td>0.0020</td>
      <td>357.0700</td>
      <td>0.0160</td>
      <td>340.4640</td>
      <td>15.4190</td>
    </tr>
    <tr>
      <th>3</th>
      <td>bez kont skrajnych (D6)</td>
      <td>pre-rejestrowana</td>
      <td>76151</td>
      <td>54.0650</td>
      <td>0.0010</td>
      <td>591.2720</td>
      <td>0.0140</td>
      <td>568.8030</td>
      <td>20.4380</td>
    </tr>
    <tr>
      <th>4</th>
      <td>aktywni nadawcy &gt;= 10 (D6)</td>
      <td>pre-rejestrowana</td>
      <td>91102</td>
      <td>29.5370</td>
      <td>0.0010</td>
      <td>548.1800</td>
      <td>0.0120</td>
      <td>525.7330</td>
      <td>20.7280</td>
    </tr>
    <tr>
      <th>5</th>
      <td>bez miasta "inne" (G6)</td>
      <td>pre-rejestrowana</td>
      <td>83358</td>
      <td>34.0770</td>
      <td>0.0010</td>
      <td>425.0310</td>
      <td>0.0100</td>
      <td>398.9530</td>
      <td>24.3670</td>
    </tr>
    <tr>
      <th>6</th>
      <td>spec_old (same_sex w bloku wieku, bez kontroli...</td>
      <td>post hoc (audyt)</td>
      <td>92754</td>
      <td>32.1230</td>
      <td>0.0010</td>
      <td>748.3080</td>
      <td>0.0160</td>
      <td>723.8230</td>
      <td>20.9770</td>
    </tr>
    <tr>
      <th>7</th>
      <td>same_sex zamiast sex_pair</td>
      <td>post hoc (audyt)</td>
      <td>92754</td>
      <td>27.1560</td>
      <td>0.0010</td>
      <td>900.7710</td>
      <td>0.0190</td>
      <td>875.5830</td>
      <td>22.3430</td>
    </tr>
    <tr>
      <th>8</th>
      <td>+ |roznica pasm|^2 (karta 3.2)</td>
      <td>pre-rejestrowana</td>
      <td>92754</td>
      <td>30.2420</td>
      <td>0.0010</td>
      <td>566.8890</td>
      <td>0.0120</td>
      <td>541.9540</td>
      <td>22.4460</td>
    </tr>
    <tr>
      <th>9</th>
      <td>+ efekty stale pasma nadawcy</td>
      <td>post hoc (audyt)</td>
      <td>92754</td>
      <td>29.3400</td>
      <td>0.0010</td>
      <td>381.0270</td>
      <td>0.0080</td>
      <td>356.7080</td>
      <td>22.7260</td>
    </tr>
    <tr>
      <th>10</th>
      <td>+ IDF-Jaccard (karta 3.2)</td>
      <td>pre-rejestrowana</td>
      <td>92754</td>
      <td>30.3240</td>
      <td>0.0010</td>
      <td>554.4640</td>
      <td>0.0120</td>
      <td>529.4710</td>
      <td>23.0240</td>
    </tr>
    <tr>
      <th>11</th>
      <td>+ kontrola sufitu 9 tagow</td>
      <td>post hoc (audyt)</td>
      <td>92754</td>
      <td>29.7440</td>
      <td>0.0010</td>
      <td>552.0470</td>
      <td>0.0120</td>
      <td>529.3020</td>
      <td>21.3760</td>
    </tr>
  </tbody>
</table>
</div>




![png](h1-hypothesis-rendered_files/h1-hypothesis-rendered_31_1.png)



### 8b. Wrażliwość z CI (post hoc: walidacja tagów)

Dla każdego z 12 scenariuszy: ΔLL stylu życia (S) i wieku+zainteresowań (WZ) jako ostatniego bloku oraz ich różnica S − WZ, z konserwatywnym CI bootstrapu klastrowego (B = 1000, po nadawcach i odbiorcach; `scripts/h1_rebase_run.py`).
Pierwsza tabela: v1, druga: v0 dla porównania.


```python
for ver in ("v1", "v0"):
    t12 = pd.read_csv(REBASE_DIR / f"sensitivity12_{ver}.csv")
    print(f"--- {ver} ---")
    display(t12.round(1))
```

    --- v1 ---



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
      <th>scenariusz</th>
      <th>status</th>
      <th>n_swipe</th>
      <th>S</th>
      <th>S_lo</th>
      <th>S_hi</th>
      <th>WZ</th>
      <th>WZ_lo</th>
      <th>WZ_hi</th>
      <th>S-WZ</th>
      <th>S-WZ_lo</th>
      <th>S-WZ_hi</th>
      <th>S-WZ_excludes0</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>0</th>
      <td>main (as-of D7, brak Hyderabadu D10)</td>
      <td>pre-rejestrowana</td>
      <td>92754</td>
      <td>30.3000</td>
      <td>7.6000</td>
      <td>114.1000</td>
      <td>554.4000</td>
      <td>368.7000</td>
      <td>953.7000</td>
      <td>-524.1000</td>
      <td>-905.6000</td>
      <td>-323.4000</td>
      <td>True</td>
    </tr>
    <tr>
      <th>1</th>
      <td>tylko prior_version (D7)</td>
      <td>pre-rejestrowana</td>
      <td>86653</td>
      <td>22.1000</td>
      <td>3.9000</td>
      <td>102.1000</td>
      <td>524.5000</td>
      <td>334.1000</td>
      <td>895.4000</td>
      <td>-502.4000</td>
      <td>-839.9000</td>
      <td>-298.1000</td>
      <td>True</td>
    </tr>
    <tr>
      <th>2</th>
      <td>oba prior_version (D7)</td>
      <td>pre-rejestrowana</td>
      <td>46863</td>
      <td>35.7000</td>
      <td>8.9000</td>
      <td>122.2000</td>
      <td>357.1000</td>
      <td>180.1000</td>
      <td>681.5000</td>
      <td>-321.3000</td>
      <td>-629.4000</td>
      <td>-131.1000</td>
      <td>True</td>
    </tr>
    <tr>
      <th>3</th>
      <td>bez kont skrajnych (D6)</td>
      <td>pre-rejestrowana</td>
      <td>76151</td>
      <td>54.1000</td>
      <td>16.9000</td>
      <td>149.6000</td>
      <td>591.3000</td>
      <td>387.6000</td>
      <td>985.9000</td>
      <td>-537.2000</td>
      <td>-915.2000</td>
      <td>-326.6000</td>
      <td>True</td>
    </tr>
    <tr>
      <th>4</th>
      <td>aktywni nadawcy &gt;= 10 (D6)</td>
      <td>pre-rejestrowana</td>
      <td>91102</td>
      <td>29.5000</td>
      <td>5.5000</td>
      <td>120.0000</td>
      <td>548.2000</td>
      <td>370.6000</td>
      <td>962.8000</td>
      <td>-518.6000</td>
      <td>-896.6000</td>
      <td>-325.6000</td>
      <td>True</td>
    </tr>
    <tr>
      <th>5</th>
      <td>bez miasta "inne" (G6)</td>
      <td>pre-rejestrowana</td>
      <td>83358</td>
      <td>34.1000</td>
      <td>5.9000</td>
      <td>121.3000</td>
      <td>425.0000</td>
      <td>293.8000</td>
      <td>779.0000</td>
      <td>-391.0000</td>
      <td>-713.0000</td>
      <td>-237.5000</td>
      <td>True</td>
    </tr>
    <tr>
      <th>6</th>
      <td>spec_old (same_sex w bloku wieku, bez kontroli...</td>
      <td>post hoc (audyt)</td>
      <td>92754</td>
      <td>32.1000</td>
      <td>6.8000</td>
      <td>122.6000</td>
      <td>748.3000</td>
      <td>470.6000</td>
      <td>1289.6000</td>
      <td>-716.2000</td>
      <td>-1231.3000</td>
      <td>-419.7000</td>
      <td>True</td>
    </tr>
    <tr>
      <th>7</th>
      <td>same_sex zamiast sex_pair</td>
      <td>post hoc (audyt)</td>
      <td>92754</td>
      <td>27.2000</td>
      <td>5.8000</td>
      <td>110.7000</td>
      <td>900.8000</td>
      <td>608.1000</td>
      <td>1442.5000</td>
      <td>-873.6000</td>
      <td>-1411.2000</td>
      <td>-558.8000</td>
      <td>True</td>
    </tr>
    <tr>
      <th>8</th>
      <td>+ |roznica pasm|^2 (karta 3.2)</td>
      <td>pre-rejestrowana</td>
      <td>92754</td>
      <td>30.2000</td>
      <td>7.6000</td>
      <td>114.0000</td>
      <td>566.9000</td>
      <td>376.4000</td>
      <td>1029.5000</td>
      <td>-536.6000</td>
      <td>-964.5000</td>
      <td>-330.2000</td>
      <td>True</td>
    </tr>
    <tr>
      <th>9</th>
      <td>+ efekty stale pasma nadawcy</td>
      <td>post hoc (audyt)</td>
      <td>92754</td>
      <td>29.3000</td>
      <td>7.2000</td>
      <td>110.6000</td>
      <td>381.0000</td>
      <td>274.0000</td>
      <td>543.7000</td>
      <td>-351.7000</td>
      <td>-500.1000</td>
      <td>-212.2000</td>
      <td>True</td>
    </tr>
    <tr>
      <th>10</th>
      <td>+ IDF-Jaccard (karta 3.2)</td>
      <td>pre-rejestrowana</td>
      <td>92754</td>
      <td>30.3000</td>
      <td>7.8000</td>
      <td>114.2000</td>
      <td>554.5000</td>
      <td>369.5000</td>
      <td>955.0000</td>
      <td>-524.1000</td>
      <td>-908.0000</td>
      <td>-327.0000</td>
      <td>True</td>
    </tr>
    <tr>
      <th>11</th>
      <td>+ kontrola sufitu 9 tagow</td>
      <td>post hoc (audyt)</td>
      <td>92754</td>
      <td>29.7000</td>
      <td>7.9000</td>
      <td>110.9000</td>
      <td>552.0000</td>
      <td>363.7000</td>
      <td>947.5000</td>
      <td>-522.3000</td>
      <td>-903.6000</td>
      <td>-323.5000</td>
      <td>True</td>
    </tr>
  </tbody>
</table>
</div>


    --- v0 ---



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
      <th>scenariusz</th>
      <th>status</th>
      <th>n_swipe</th>
      <th>S</th>
      <th>S_lo</th>
      <th>S_hi</th>
      <th>WZ</th>
      <th>WZ_lo</th>
      <th>WZ_hi</th>
      <th>S-WZ</th>
      <th>S-WZ_lo</th>
      <th>S-WZ_hi</th>
      <th>S-WZ_excludes0</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>0</th>
      <td>main (as-of D7, brak Hyderabadu D10)</td>
      <td>pre-rejestrowana</td>
      <td>92754</td>
      <td>40.5000</td>
      <td>10.4000</td>
      <td>129.4000</td>
      <td>545.0000</td>
      <td>357.8000</td>
      <td>940.1000</td>
      <td>-504.5000</td>
      <td>-883.4000</td>
      <td>-300.8000</td>
      <td>True</td>
    </tr>
    <tr>
      <th>1</th>
      <td>tylko prior_version (D7)</td>
      <td>pre-rejestrowana</td>
      <td>86653</td>
      <td>29.0000</td>
      <td>6.3000</td>
      <td>107.5000</td>
      <td>515.5000</td>
      <td>320.6000</td>
      <td>878.4000</td>
      <td>-486.6000</td>
      <td>-815.0000</td>
      <td>-278.8000</td>
      <td>True</td>
    </tr>
    <tr>
      <th>2</th>
      <td>oba prior_version (D7)</td>
      <td>pre-rejestrowana</td>
      <td>46863</td>
      <td>37.3000</td>
      <td>9.9000</td>
      <td>118.3000</td>
      <td>353.6000</td>
      <td>175.2000</td>
      <td>684.7000</td>
      <td>-316.4000</td>
      <td>-636.1000</td>
      <td>-120.2000</td>
      <td>True</td>
    </tr>
    <tr>
      <th>3</th>
      <td>bez kont skrajnych (D6)</td>
      <td>pre-rejestrowana</td>
      <td>76151</td>
      <td>66.1000</td>
      <td>23.4000</td>
      <td>162.8000</td>
      <td>582.4000</td>
      <td>376.1000</td>
      <td>989.8000</td>
      <td>-516.3000</td>
      <td>-911.3000</td>
      <td>-293.0000</td>
      <td>True</td>
    </tr>
    <tr>
      <th>4</th>
      <td>aktywni nadawcy &gt;= 10 (D6)</td>
      <td>pre-rejestrowana</td>
      <td>91102</td>
      <td>39.4000</td>
      <td>9.0000</td>
      <td>129.6000</td>
      <td>539.0000</td>
      <td>367.2000</td>
      <td>959.4000</td>
      <td>-499.6000</td>
      <td>-887.3000</td>
      <td>-302.6000</td>
      <td>True</td>
    </tr>
    <tr>
      <th>5</th>
      <td>bez miasta "inne" (G6)</td>
      <td>pre-rejestrowana</td>
      <td>83358</td>
      <td>41.5000</td>
      <td>10.8000</td>
      <td>129.2000</td>
      <td>414.1000</td>
      <td>281.5000</td>
      <td>786.4000</td>
      <td>-372.6000</td>
      <td>-696.3000</td>
      <td>-210.7000</td>
      <td>True</td>
    </tr>
    <tr>
      <th>6</th>
      <td>spec_old (same_sex w bloku wieku, bez kontroli...</td>
      <td>post hoc (audyt)</td>
      <td>92754</td>
      <td>41.4000</td>
      <td>9.5000</td>
      <td>131.9000</td>
      <td>739.1000</td>
      <td>461.9000</td>
      <td>1277.6000</td>
      <td>-697.8000</td>
      <td>-1219.3000</td>
      <td>-395.7000</td>
      <td>True</td>
    </tr>
    <tr>
      <th>7</th>
      <td>same_sex zamiast sex_pair</td>
      <td>post hoc (audyt)</td>
      <td>92754</td>
      <td>36.1000</td>
      <td>8.3000</td>
      <td>123.3000</td>
      <td>889.9000</td>
      <td>591.9000</td>
      <td>1431.3000</td>
      <td>-853.9000</td>
      <td>-1389.2000</td>
      <td>-550.7000</td>
      <td>True</td>
    </tr>
    <tr>
      <th>8</th>
      <td>+ |roznica pasm|^2 (karta 3.2)</td>
      <td>pre-rejestrowana</td>
      <td>92754</td>
      <td>40.4000</td>
      <td>10.2000</td>
      <td>129.4000</td>
      <td>557.6000</td>
      <td>365.8000</td>
      <td>1009.5000</td>
      <td>-517.2000</td>
      <td>-945.8000</td>
      <td>-310.4000</td>
      <td>True</td>
    </tr>
    <tr>
      <th>9</th>
      <td>+ efekty stale pasma nadawcy</td>
      <td>post hoc (audyt)</td>
      <td>92754</td>
      <td>38.5000</td>
      <td>9.5000</td>
      <td>122.3000</td>
      <td>372.6000</td>
      <td>262.2000</td>
      <td>540.2000</td>
      <td>-334.1000</td>
      <td>-481.9000</td>
      <td>-193.9000</td>
      <td>True</td>
    </tr>
    <tr>
      <th>10</th>
      <td>+ IDF-Jaccard (karta 3.2)</td>
      <td>pre-rejestrowana</td>
      <td>92754</td>
      <td>40.4000</td>
      <td>10.3000</td>
      <td>129.5000</td>
      <td>545.8000</td>
      <td>361.9000</td>
      <td>943.4000</td>
      <td>-505.4000</td>
      <td>-883.6000</td>
      <td>-303.2000</td>
      <td>True</td>
    </tr>
    <tr>
      <th>11</th>
      <td>+ kontrola sufitu 9 tagow</td>
      <td>post hoc (audyt)</td>
      <td>92754</td>
      <td>39.6000</td>
      <td>11.3000</td>
      <td>123.0000</td>
      <td>543.1000</td>
      <td>357.4000</td>
      <td>940.1000</td>
      <td>-503.5000</td>
      <td>-879.1000</td>
      <td>-299.7000</td>
      <td>True</td>
    </tr>
  </tbody>
</table>
</div>


## 9. Czy styl życia pomaga u nowych osób? Walidacja krzyżowa po nadawcach (D18, Z5)

5 foldów, każdy nadawca w jednym foldzie. Metryki: logloss, AUC, **AUC-PR** (dodane). Odchylenie między foldami opisuje zmienność uczenia, ale nie przedział różnicy modeli:
dlatego poniżej **sparowane różnice** liczone na predykcjach out-of-fold z bootstrapem po nadawcach (bootstrap jest warunkowy na dopasowanych modelach foldów, bez ponownego uczenia).
Dodatnie wartości = poprawa (dla logloss: spadek straty).


```python
cv_res = cached("cv_res", lambda: h1.grouped_cv_h1(df, n_splits=N_FOLDS, seed=SEED))
keep = ["null", "controls", "age", "interests", "lifestyle", "age_interests", "full"]
cv_summary = cv_res.groupby("block")[["logloss", "auc", "auc_pr"]].agg(["mean", "std"]).loc[keep]
print("Średnie testowe z 5 foldów (± odchylenie między foldami)")
display(cv_summary.round(4))
```

    Średnie testowe z 5 foldów (± odchylenie między foldami)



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
      <td>0.5116</td>
      <td>0.0320</td>
      <td>0.5000</td>
      <td>0.0000</td>
      <td>0.2077</td>
      <td>0.0238</td>
    </tr>
    <tr>
      <th>controls</th>
      <td>0.4946</td>
      <td>0.0316</td>
      <td>0.6160</td>
      <td>0.0108</td>
      <td>0.2781</td>
      <td>0.0347</td>
    </tr>
    <tr>
      <th>age</th>
      <td>0.4892</td>
      <td>0.0326</td>
      <td>0.6424</td>
      <td>0.0116</td>
      <td>0.3091</td>
      <td>0.0240</td>
    </tr>
    <tr>
      <th>interests</th>
      <td>0.4946</td>
      <td>0.0315</td>
      <td>0.6212</td>
      <td>0.0079</td>
      <td>0.2792</td>
      <td>0.0258</td>
    </tr>
    <tr>
      <th>lifestyle</th>
      <td>0.4948</td>
      <td>0.0319</td>
      <td>0.6210</td>
      <td>0.0042</td>
      <td>0.2786</td>
      <td>0.0227</td>
    </tr>
    <tr>
      <th>age_interests</th>
      <td>0.4892</td>
      <td>0.0325</td>
      <td>0.6431</td>
      <td>0.0115</td>
      <td>0.3090</td>
      <td>0.0214</td>
    </tr>
    <tr>
      <th>full</th>
      <td>0.4895</td>
      <td>0.0328</td>
      <td>0.6430</td>
      <td>0.0118</td>
      <td>0.3054</td>
      <td>0.0199</td>
    </tr>
  </tbody>
</table>
</div>



```python
oof = cached("oof", lambda: h1_audit.oof_predictions(df, n_splits=N_FOLDS, seed=SEED))
cv_diff = cached(
    "cv_diff", lambda: h1_audit.paired_cv_differences(oof, n_boot=N_BOOT_CV, seed=SEED)
)
display(cv_diff[cv_diff["definition"] == "last"].round(5).reset_index(drop=True))
print("Definicja 'first' (przyrost ponad same kontrole):")
display(cv_diff[cv_diff["definition"] == "first"].round(5).reset_index(drop=True))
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
      <th>metric</th>
      <th>definition</th>
      <th>contrast</th>
      <th>estimate</th>
      <th>ci_low</th>
      <th>ci_high</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>0</th>
      <td>logloss</td>
      <td>last</td>
      <td>gain: lifestyle</td>
      <td>-0.0002</td>
      <td>-0.0008</td>
      <td>0.0004</td>
    </tr>
    <tr>
      <th>1</th>
      <td>logloss</td>
      <td>last</td>
      <td>gain: age+interests</td>
      <td>0.0053</td>
      <td>0.0022</td>
      <td>0.0086</td>
    </tr>
    <tr>
      <th>2</th>
      <td>logloss</td>
      <td>last</td>
      <td>gain: interests</td>
      <td>0.0000</td>
      <td>-0.0006</td>
      <td>0.0006</td>
    </tr>
    <tr>
      <th>3</th>
      <td>logloss</td>
      <td>last</td>
      <td>gain: age</td>
      <td>0.0053</td>
      <td>0.0021</td>
      <td>0.0086</td>
    </tr>
    <tr>
      <th>4</th>
      <td>logloss</td>
      <td>last</td>
      <td>lifestyle - age+interests</td>
      <td>-0.0055</td>
      <td>-0.0087</td>
      <td>-0.0024</td>
    </tr>
    <tr>
      <th>5</th>
      <td>logloss</td>
      <td>last</td>
      <td>lifestyle - interests</td>
      <td>-0.0002</td>
      <td>-0.0010</td>
      <td>0.0005</td>
    </tr>
    <tr>
      <th>6</th>
      <td>logloss</td>
      <td>last</td>
      <td>lifestyle - age</td>
      <td>-0.0055</td>
      <td>-0.0089</td>
      <td>-0.0022</td>
    </tr>
    <tr>
      <th>7</th>
      <td>auc</td>
      <td>last</td>
      <td>gain: lifestyle</td>
      <td>0.0007</td>
      <td>-0.0015</td>
      <td>0.0030</td>
    </tr>
    <tr>
      <th>8</th>
      <td>auc</td>
      <td>last</td>
      <td>gain: age+interests</td>
      <td>0.0252</td>
      <td>0.0148</td>
      <td>0.0349</td>
    </tr>
    <tr>
      <th>9</th>
      <td>auc</td>
      <td>last</td>
      <td>gain: interests</td>
      <td>0.0002</td>
      <td>-0.0021</td>
      <td>0.0023</td>
    </tr>
    <tr>
      <th>10</th>
      <td>auc</td>
      <td>last</td>
      <td>gain: age</td>
      <td>0.0231</td>
      <td>0.0130</td>
      <td>0.0330</td>
    </tr>
    <tr>
      <th>11</th>
      <td>auc</td>
      <td>last</td>
      <td>lifestyle - age+interests</td>
      <td>-0.0245</td>
      <td>-0.0353</td>
      <td>-0.0133</td>
    </tr>
    <tr>
      <th>12</th>
      <td>auc</td>
      <td>last</td>
      <td>lifestyle - interests</td>
      <td>0.0005</td>
      <td>-0.0027</td>
      <td>0.0035</td>
    </tr>
    <tr>
      <th>13</th>
      <td>auc</td>
      <td>last</td>
      <td>lifestyle - age</td>
      <td>-0.0224</td>
      <td>-0.0331</td>
      <td>-0.0115</td>
    </tr>
    <tr>
      <th>14</th>
      <td>auc_pr</td>
      <td>last</td>
      <td>gain: lifestyle</td>
      <td>-0.0022</td>
      <td>-0.0063</td>
      <td>0.0012</td>
    </tr>
    <tr>
      <th>15</th>
      <td>auc_pr</td>
      <td>last</td>
      <td>gain: age+interests</td>
      <td>0.0286</td>
      <td>0.0162</td>
      <td>0.0430</td>
    </tr>
    <tr>
      <th>16</th>
      <td>auc_pr</td>
      <td>last</td>
      <td>gain: interests</td>
      <td>-0.0010</td>
      <td>-0.0054</td>
      <td>0.0029</td>
    </tr>
    <tr>
      <th>17</th>
      <td>auc_pr</td>
      <td>last</td>
      <td>gain: age</td>
      <td>0.0279</td>
      <td>0.0153</td>
      <td>0.0440</td>
    </tr>
    <tr>
      <th>18</th>
      <td>auc_pr</td>
      <td>last</td>
      <td>lifestyle - age+interests</td>
      <td>-0.0309</td>
      <td>-0.0485</td>
      <td>-0.0172</td>
    </tr>
    <tr>
      <th>19</th>
      <td>auc_pr</td>
      <td>last</td>
      <td>lifestyle - interests</td>
      <td>-0.0012</td>
      <td>-0.0060</td>
      <td>0.0029</td>
    </tr>
    <tr>
      <th>20</th>
      <td>auc_pr</td>
      <td>last</td>
      <td>lifestyle - age</td>
      <td>-0.0302</td>
      <td>-0.0493</td>
      <td>-0.0157</td>
    </tr>
  </tbody>
</table>
</div>


    Definicja 'first' (przyrost ponad same kontrole):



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
      <th>metric</th>
      <th>definition</th>
      <th>contrast</th>
      <th>estimate</th>
      <th>ci_low</th>
      <th>ci_high</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>0</th>
      <td>logloss</td>
      <td>first</td>
      <td>gain: lifestyle</td>
      <td>-0.0002</td>
      <td>-0.0009</td>
      <td>0.0004</td>
    </tr>
    <tr>
      <th>1</th>
      <td>logloss</td>
      <td>first</td>
      <td>gain: age+interests</td>
      <td>0.0053</td>
      <td>0.0021</td>
      <td>0.0085</td>
    </tr>
    <tr>
      <th>2</th>
      <td>logloss</td>
      <td>first</td>
      <td>gain: interests</td>
      <td>-0.0000</td>
      <td>-0.0006</td>
      <td>0.0006</td>
    </tr>
    <tr>
      <th>3</th>
      <td>logloss</td>
      <td>first</td>
      <td>gain: age</td>
      <td>0.0053</td>
      <td>0.0022</td>
      <td>0.0086</td>
    </tr>
    <tr>
      <th>4</th>
      <td>logloss</td>
      <td>first</td>
      <td>lifestyle - age+interests</td>
      <td>-0.0055</td>
      <td>-0.0087</td>
      <td>-0.0024</td>
    </tr>
    <tr>
      <th>5</th>
      <td>logloss</td>
      <td>first</td>
      <td>lifestyle - interests</td>
      <td>-0.0002</td>
      <td>-0.0010</td>
      <td>0.0006</td>
    </tr>
    <tr>
      <th>6</th>
      <td>logloss</td>
      <td>first</td>
      <td>lifestyle - age</td>
      <td>-0.0056</td>
      <td>-0.0090</td>
      <td>-0.0023</td>
    </tr>
    <tr>
      <th>7</th>
      <td>auc</td>
      <td>first</td>
      <td>gain: lifestyle</td>
      <td>0.0099</td>
      <td>0.0036</td>
      <td>0.0164</td>
    </tr>
    <tr>
      <th>8</th>
      <td>auc</td>
      <td>first</td>
      <td>gain: age+interests</td>
      <td>0.0343</td>
      <td>0.0220</td>
      <td>0.0459</td>
    </tr>
    <tr>
      <th>9</th>
      <td>auc</td>
      <td>first</td>
      <td>gain: interests</td>
      <td>0.0067</td>
      <td>0.0005</td>
      <td>0.0122</td>
    </tr>
    <tr>
      <th>10</th>
      <td>auc</td>
      <td>first</td>
      <td>gain: age</td>
      <td>0.0333</td>
      <td>0.0206</td>
      <td>0.0451</td>
    </tr>
    <tr>
      <th>11</th>
      <td>auc</td>
      <td>first</td>
      <td>lifestyle - age+interests</td>
      <td>-0.0245</td>
      <td>-0.0353</td>
      <td>-0.0133</td>
    </tr>
    <tr>
      <th>12</th>
      <td>auc</td>
      <td>first</td>
      <td>lifestyle - interests</td>
      <td>0.0032</td>
      <td>-0.0033</td>
      <td>0.0093</td>
    </tr>
    <tr>
      <th>13</th>
      <td>auc</td>
      <td>first</td>
      <td>lifestyle - age</td>
      <td>-0.0234</td>
      <td>-0.0345</td>
      <td>-0.0117</td>
    </tr>
    <tr>
      <th>14</th>
      <td>auc_pr</td>
      <td>first</td>
      <td>gain: lifestyle</td>
      <td>0.0048</td>
      <td>-0.0034</td>
      <td>0.0107</td>
    </tr>
    <tr>
      <th>15</th>
      <td>auc_pr</td>
      <td>first</td>
      <td>gain: age+interests</td>
      <td>0.0357</td>
      <td>0.0202</td>
      <td>0.0519</td>
    </tr>
    <tr>
      <th>16</th>
      <td>auc_pr</td>
      <td>first</td>
      <td>gain: interests</td>
      <td>0.0037</td>
      <td>-0.0050</td>
      <td>0.0094</td>
    </tr>
    <tr>
      <th>17</th>
      <td>auc_pr</td>
      <td>first</td>
      <td>gain: age</td>
      <td>0.0365</td>
      <td>0.0208</td>
      <td>0.0550</td>
    </tr>
    <tr>
      <th>18</th>
      <td>auc_pr</td>
      <td>first</td>
      <td>lifestyle - age+interests</td>
      <td>-0.0309</td>
      <td>-0.0485</td>
      <td>-0.0172</td>
    </tr>
    <tr>
      <th>19</th>
      <td>auc_pr</td>
      <td>first</td>
      <td>lifestyle - interests</td>
      <td>0.0011</td>
      <td>-0.0050</td>
      <td>0.0069</td>
    </tr>
    <tr>
      <th>20</th>
      <td>auc_pr</td>
      <td>first</td>
      <td>lifestyle - age</td>
      <td>-0.0316</td>
      <td>-0.0521</td>
      <td>-0.0167</td>
    </tr>
  </tbody>
</table>
</div>



```python
cv_lv = cached("cv_lv", lambda: h1_rebase.cv_levels(oof, n_boot=N_BOOT_CV, seed=SEED))
print("Poziomy zbiorcze out-of-fold (CI: bootstrap po nadawcach, warunkowy na modelach foldów):")
display(cv_lv.pivot(index="model", columns="metric", values="estimate").round(4))
```

    Poziomy zbiorcze out-of-fold (CI: bootstrap po nadawcach, warunkowy na modelach foldów):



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
      <th>model</th>
      <th></th>
      <th></th>
      <th></th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>age</th>
      <td>0.6384</td>
      <td>0.3018</td>
      <td>0.4884</td>
    </tr>
    <tr>
      <th>age_interests</th>
      <td>0.6395</td>
      <td>0.3011</td>
      <td>0.4885</td>
    </tr>
    <tr>
      <th>age_lifestyle</th>
      <td>0.6400</td>
      <td>0.2998</td>
      <td>0.4887</td>
    </tr>
    <tr>
      <th>controls</th>
      <td>0.6051</td>
      <td>0.2653</td>
      <td>0.4937</td>
    </tr>
    <tr>
      <th>full</th>
      <td>0.6402</td>
      <td>0.2988</td>
      <td>0.4887</td>
    </tr>
    <tr>
      <th>interests</th>
      <td>0.6118</td>
      <td>0.2691</td>
      <td>0.4937</td>
    </tr>
    <tr>
      <th>interests_lifestyle</th>
      <td>0.6171</td>
      <td>0.2709</td>
      <td>0.4939</td>
    </tr>
    <tr>
      <th>lifestyle</th>
      <td>0.6150</td>
      <td>0.2702</td>
      <td>0.4940</td>
    </tr>
  </tbody>
</table>
</div>


## 9b. Wrażliwość na słownik tagów (Z4; post hoc: walidacja tagów)

Klasyfikacja tagów na hobby i styl życia pochodzi od **jednego recenzenta** (nie w pełni ślepego, bez testu powtórnego; `docs/tag-validation/decisions.md`). Sprawdzamy, jak H1 zależy od tej klasyfikacji:
v0 (mapowanie agenta), konsensus tylko A (mapowanie surowych tagów), tylko B (kategorie), A + B i v1 (A + B + scalenia). Dla każdego: ΔLL bloków (średnia po kolejnościach) z CI (bootstrap po nadawcach i odbiorcach, konserwatywny = szerszy),
różnice styl życia − zainteresowania / − wiek / − (wiek+zainteresowania), stosunek styl życia / zainteresowania oraz CV (ΔlogLoss stylu życia jako ostatniego bloku). Losowania są **te same** we wszystkich słownikach, więc różnice między słownikami liczymy parami.


```python
dict_tbl = pd.read_csv(REBASE_DIR / "dictionary_sensitivity.csv")
keep = [
    c
    for c in dict_tbl.columns
    if "excludes0" not in c and not c.endswith("[last] lo") and not c.endswith("[last] hi")
]
display(dict_tbl[keep].set_index("label").T.round(3))

# blok v1 z notebooka = wiersz „vi” tabeli zbiorczej
mv = block_ci.set_index(["quantity", "definition"])
assert (
    abs(
        mv.loc[("ratio: lifestyle / interests", "mean"), "estimate"]
        - dict_tbl.set_index("scenario").loc["vi", "ratio: lifestyle / interests [mean]"]
    )
    < 1e-6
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
      <th>label</th>
      <th>v0</th>
      <th>konsensus A+B</th>
      <th>konsensus A</th>
      <th>konsensus B</th>
      <th>v1</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>scenario</th>
      <td>i</td>
      <td>ii</td>
      <td>iii</td>
      <td>iv</td>
      <td>vi</td>
    </tr>
    <tr>
      <th>dll: age [mean]</th>
      <td>533.1895</td>
      <td>533.4196</td>
      <td>533.2087</td>
      <td>533.4054</td>
      <td>533.7716</td>
    </tr>
    <tr>
      <th>dll: age [mean] lo</th>
      <td>340.1880</td>
      <td>341.6962</td>
      <td>340.0743</td>
      <td>341.6664</td>
      <td>341.7788</td>
    </tr>
    <tr>
      <th>dll: age [mean] hi</th>
      <td>914.9878</td>
      <td>915.4302</td>
      <td>914.6672</td>
      <td>915.7515</td>
      <td>915.3874</td>
    </tr>
    <tr>
      <th>dll: age [last]</th>
      <td>528.2500</td>
      <td>528.7958</td>
      <td>528.3217</td>
      <td>528.7244</td>
      <td>529.4986</td>
    </tr>
    <tr>
      <th>dll: interests [mean]</th>
      <td>13.9264</td>
      <td>23.6450</td>
      <td>13.9723</td>
      <td>23.5474</td>
      <td>23.0897</td>
    </tr>
    <tr>
      <th>dll: interests [mean] lo</th>
      <td>2.3125</td>
      <td>4.2686</td>
      <td>2.3390</td>
      <td>4.2195</td>
      <td>4.0855</td>
    </tr>
    <tr>
      <th>dll: interests [mean] hi</th>
      <td>101.4238</td>
      <td>118.4219</td>
      <td>101.4605</td>
      <td>118.1334</td>
      <td>116.6786</td>
    </tr>
    <tr>
      <th>dll: interests [last]</th>
      <td>13.4997</td>
      <td>24.1055</td>
      <td>13.6030</td>
      <td>23.9469</td>
      <td>22.9936</td>
    </tr>
    <tr>
      <th>dll: lifestyle [mean]</th>
      <td>42.5085</td>
      <td>40.3682</td>
      <td>42.4475</td>
      <td>40.5104</td>
      <td>32.5852</td>
    </tr>
    <tr>
      <th>dll: lifestyle [mean] lo</th>
      <td>10.9739</td>
      <td>11.4676</td>
      <td>10.9919</td>
      <td>11.3165</td>
      <td>8.8724</td>
    </tr>
    <tr>
      <th>dll: lifestyle [mean] hi</th>
      <td>135.9383</td>
      <td>130.1902</td>
      <td>135.3310</td>
      <td>129.9872</td>
      <td>118.3784</td>
    </tr>
    <tr>
      <th>dll: lifestyle [last]</th>
      <td>40.4562</td>
      <td>38.3201</td>
      <td>40.4302</td>
      <td>38.4418</td>
      <td>30.3338</td>
    </tr>
    <tr>
      <th>diff: lifestyle - interests [mean]</th>
      <td>28.5821</td>
      <td>16.7232</td>
      <td>28.4752</td>
      <td>16.9630</td>
      <td>9.4955</td>
    </tr>
    <tr>
      <th>diff: lifestyle - interests [mean] lo</th>
      <td>-62.0411</td>
      <td>-75.6286</td>
      <td>-61.9792</td>
      <td>-75.1742</td>
      <td>-78.1705</td>
    </tr>
    <tr>
      <th>diff: lifestyle - interests [mean] hi</th>
      <td>112.4909</td>
      <td>99.3468</td>
      <td>112.2630</td>
      <td>99.6556</td>
      <td>88.9280</td>
    </tr>
    <tr>
      <th>diff: lifestyle - interests [last]</th>
      <td>26.9565</td>
      <td>14.2146</td>
      <td>26.8272</td>
      <td>14.4949</td>
      <td>7.3402</td>
    </tr>
    <tr>
      <th>diff: lifestyle - age [mean]</th>
      <td>-490.6809</td>
      <td>-493.0513</td>
      <td>-490.7612</td>
      <td>-492.8950</td>
      <td>-501.1863</td>
    </tr>
    <tr>
      <th>diff: lifestyle - age [mean] lo</th>
      <td>-847.2194</td>
      <td>-851.4682</td>
      <td>-846.3019</td>
      <td>-851.3130</td>
      <td>-857.1004</td>
    </tr>
    <tr>
      <th>diff: lifestyle - age [mean] hi</th>
      <td>-273.0922</td>
      <td>-277.2705</td>
      <td>-273.2377</td>
      <td>-277.1992</td>
      <td>-277.9873</td>
    </tr>
    <tr>
      <th>diff: lifestyle - age [last]</th>
      <td>-487.7938</td>
      <td>-490.4757</td>
      <td>-487.8914</td>
      <td>-490.2826</td>
      <td>-499.1648</td>
    </tr>
    <tr>
      <th>diff: lifestyle - age+interests [mean]</th>
      <td>-504.5615</td>
      <td>-516.6077</td>
      <td>-504.6711</td>
      <td>-516.3754</td>
      <td>-524.1880</td>
    </tr>
    <tr>
      <th>diff: lifestyle - age+interests [mean] lo</th>
      <td>-883.1223</td>
      <td>-902.2128</td>
      <td>-883.3043</td>
      <td>-901.9799</td>
      <td>-905.7296</td>
    </tr>
    <tr>
      <th>diff: lifestyle - age+interests [mean] hi</th>
      <td>-300.7521</td>
      <td>-320.8840</td>
      <td>-301.0933</td>
      <td>-320.4488</td>
      <td>-323.6097</td>
    </tr>
    <tr>
      <th>diff: lifestyle - age+interests [last]</th>
      <td>-504.5157</td>
      <td>-516.5191</td>
      <td>-504.6086</td>
      <td>-516.3082</td>
      <td>-524.1000</td>
    </tr>
    <tr>
      <th>ratio: lifestyle / interests [mean]</th>
      <td>3.0524</td>
      <td>1.7073</td>
      <td>3.0380</td>
      <td>1.7204</td>
      <td>1.4112</td>
    </tr>
    <tr>
      <th>ratio: lifestyle / interests [mean] lo</th>
      <td>0.2651</td>
      <td>0.2218</td>
      <td>0.2649</td>
      <td>0.2228</td>
      <td>0.1752</td>
    </tr>
    <tr>
      <th>ratio: lifestyle / interests [mean] hi</th>
      <td>26.0345</td>
      <td>14.8625</td>
      <td>25.9276</td>
      <td>14.9793</td>
      <td>13.1751</td>
    </tr>
    <tr>
      <th>ratio: lifestyle / interests [last]</th>
      <td>2.9968</td>
      <td>1.5897</td>
      <td>2.9722</td>
      <td>1.6053</td>
      <td>1.3192</td>
    </tr>
    <tr>
      <th>share: age [mean]</th>
      <td>0.9043</td>
      <td>0.8929</td>
      <td>0.9043</td>
      <td>0.8928</td>
      <td>0.9055</td>
    </tr>
    <tr>
      <th>share: age [mean] lo</th>
      <td>0.7319</td>
      <td>0.6981</td>
      <td>0.7315</td>
      <td>0.6975</td>
      <td>0.7082</td>
    </tr>
    <tr>
      <th>share: age [mean] hi</th>
      <td>0.9562</td>
      <td>0.9512</td>
      <td>0.9561</td>
      <td>0.9514</td>
      <td>0.9597</td>
    </tr>
    <tr>
      <th>cv dlogloss lifestyle last</th>
      <td>-0.0000</td>
      <td>-0.0001</td>
      <td>-0.0001</td>
      <td>-0.0001</td>
      <td>-0.0002</td>
    </tr>
    <tr>
      <th>cv dlogloss lifestyle last lo</th>
      <td>-0.0007</td>
      <td>-0.0008</td>
      <td>-0.0007</td>
      <td>-0.0008</td>
      <td>-0.0008</td>
    </tr>
    <tr>
      <th>cv dlogloss lifestyle last hi</th>
      <td>0.0006</td>
      <td>0.0005</td>
      <td>0.0006</td>
      <td>0.0005</td>
      <td>0.0004</td>
    </tr>
  </tbody>
</table>
</div>


**Zmiana względem v0 (parami, te same losowania).** `ci_low`/`ci_high` = konserwatywny (szerszy) z przedziałów po nadawcach i po odbiorcach.


```python
chg = pd.read_csv(REBASE_DIR / "dictionary_change_vs_v0.csv")
want = [
    "dll: interests",
    "dll: lifestyle",
    "dll: age",
    "diff: lifestyle - interests",
    "ratio: lifestyle / interests",
]
display(
    chg[(chg["definition"] == "mean") & chg["quantity"].isin(want)].round(2).reset_index(drop=True)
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
      <th>scenario</th>
      <th>quantity</th>
      <th>definition</th>
      <th>estimate</th>
      <th>ci_low_sender</th>
      <th>ci_high_sender</th>
      <th>ci_low_receiver</th>
      <th>ci_high_receiver</th>
      <th>ci_low</th>
      <th>ci_high</th>
      <th>wider_is</th>
      <th>excludes_zero</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>0</th>
      <td>ii</td>
      <td>dll: age</td>
      <td>mean</td>
      <td>0.2300</td>
      <td>-1.4000</td>
      <td>2.5800</td>
      <td>-1.0800</td>
      <td>1.4500</td>
      <td>-1.4000</td>
      <td>2.5800</td>
      <td>sender</td>
      <td>False</td>
    </tr>
    <tr>
      <th>1</th>
      <td>ii</td>
      <td>dll: interests</td>
      <td>mean</td>
      <td>9.7200</td>
      <td>-24.2000</td>
      <td>55.8200</td>
      <td>1.4000</td>
      <td>18.4400</td>
      <td>-24.2000</td>
      <td>55.8200</td>
      <td>sender</td>
      <td>False</td>
    </tr>
    <tr>
      <th>2</th>
      <td>ii</td>
      <td>dll: lifestyle</td>
      <td>mean</td>
      <td>-2.1400</td>
      <td>-16.0700</td>
      <td>11.4000</td>
      <td>-7.0800</td>
      <td>2.4300</td>
      <td>-16.0700</td>
      <td>11.4000</td>
      <td>sender</td>
      <td>False</td>
    </tr>
    <tr>
      <th>3</th>
      <td>ii</td>
      <td>diff: lifestyle - interests</td>
      <td>mean</td>
      <td>-11.8600</td>
      <td>-65.2700</td>
      <td>33.0500</td>
      <td>-24.0800</td>
      <td>-0.1500</td>
      <td>-65.2700</td>
      <td>33.0500</td>
      <td>sender</td>
      <td>False</td>
    </tr>
    <tr>
      <th>4</th>
      <td>ii</td>
      <td>ratio: lifestyle / interests</td>
      <td>mean</td>
      <td>-1.3500</td>
      <td>-17.0800</td>
      <td>3.6100</td>
      <td>-6.6700</td>
      <td>-0.0600</td>
      <td>-17.0800</td>
      <td>3.6100</td>
      <td>sender</td>
      <td>False</td>
    </tr>
    <tr>
      <th>5</th>
      <td>iii</td>
      <td>dll: age</td>
      <td>mean</td>
      <td>0.0200</td>
      <td>-0.5500</td>
      <td>0.5400</td>
      <td>-0.2200</td>
      <td>0.3200</td>
      <td>-0.5500</td>
      <td>0.5400</td>
      <td>sender</td>
      <td>False</td>
    </tr>
    <tr>
      <th>6</th>
      <td>iii</td>
      <td>dll: interests</td>
      <td>mean</td>
      <td>0.0500</td>
      <td>-0.2300</td>
      <td>0.3900</td>
      <td>-0.0400</td>
      <td>0.1600</td>
      <td>-0.2300</td>
      <td>0.3900</td>
      <td>sender</td>
      <td>False</td>
    </tr>
    <tr>
      <th>7</th>
      <td>iii</td>
      <td>dll: lifestyle</td>
      <td>mean</td>
      <td>-0.0600</td>
      <td>-0.6300</td>
      <td>0.6900</td>
      <td>-0.7100</td>
      <td>0.5700</td>
      <td>-0.6300</td>
      <td>0.6900</td>
      <td>sender</td>
      <td>False</td>
    </tr>
    <tr>
      <th>8</th>
      <td>iii</td>
      <td>diff: lifestyle - interests</td>
      <td>mean</td>
      <td>-0.1100</td>
      <td>-0.7000</td>
      <td>0.7100</td>
      <td>-0.7700</td>
      <td>0.5200</td>
      <td>-0.7000</td>
      <td>0.7100</td>
      <td>sender</td>
      <td>False</td>
    </tr>
    <tr>
      <th>9</th>
      <td>iii</td>
      <td>ratio: lifestyle / interests</td>
      <td>mean</td>
      <td>-0.0100</td>
      <td>-0.2500</td>
      <td>0.2000</td>
      <td>-0.1100</td>
      <td>0.0400</td>
      <td>-0.2500</td>
      <td>0.2000</td>
      <td>sender</td>
      <td>False</td>
    </tr>
    <tr>
      <th>10</th>
      <td>iv</td>
      <td>dll: age</td>
      <td>mean</td>
      <td>0.2200</td>
      <td>-1.4200</td>
      <td>2.4600</td>
      <td>-1.0100</td>
      <td>1.4400</td>
      <td>-1.4200</td>
      <td>2.4600</td>
      <td>sender</td>
      <td>False</td>
    </tr>
    <tr>
      <th>11</th>
      <td>iv</td>
      <td>dll: interests</td>
      <td>mean</td>
      <td>9.6200</td>
      <td>-24.1500</td>
      <td>55.6100</td>
      <td>1.3500</td>
      <td>18.3700</td>
      <td>-24.1500</td>
      <td>55.6100</td>
      <td>sender</td>
      <td>False</td>
    </tr>
    <tr>
      <th>12</th>
      <td>iv</td>
      <td>dll: lifestyle</td>
      <td>mean</td>
      <td>-2.0000</td>
      <td>-16.2400</td>
      <td>11.7300</td>
      <td>-6.8000</td>
      <td>2.5300</td>
      <td>-16.2400</td>
      <td>11.7300</td>
      <td>sender</td>
      <td>False</td>
    </tr>
    <tr>
      <th>13</th>
      <td>iv</td>
      <td>diff: lifestyle - interests</td>
      <td>mean</td>
      <td>-11.6200</td>
      <td>-64.8000</td>
      <td>32.6800</td>
      <td>-23.7200</td>
      <td>0.2800</td>
      <td>-64.8000</td>
      <td>32.6800</td>
      <td>sender</td>
      <td>False</td>
    </tr>
    <tr>
      <th>14</th>
      <td>iv</td>
      <td>ratio: lifestyle / interests</td>
      <td>mean</td>
      <td>-1.3300</td>
      <td>-17.0800</td>
      <td>3.6300</td>
      <td>-6.6400</td>
      <td>-0.0500</td>
      <td>-17.0800</td>
      <td>3.6300</td>
      <td>sender</td>
      <td>False</td>
    </tr>
    <tr>
      <th>15</th>
      <td>vi</td>
      <td>dll: age</td>
      <td>mean</td>
      <td>0.5800</td>
      <td>-1.1700</td>
      <td>3.0300</td>
      <td>-0.9300</td>
      <td>2.1000</td>
      <td>-1.1700</td>
      <td>3.0300</td>
      <td>sender</td>
      <td>False</td>
    </tr>
    <tr>
      <th>16</th>
      <td>vi</td>
      <td>dll: interests</td>
      <td>mean</td>
      <td>9.1600</td>
      <td>-24.6300</td>
      <td>54.3900</td>
      <td>1.0300</td>
      <td>17.9200</td>
      <td>-24.6300</td>
      <td>54.3900</td>
      <td>sender</td>
      <td>False</td>
    </tr>
    <tr>
      <th>17</th>
      <td>vi</td>
      <td>dll: lifestyle</td>
      <td>mean</td>
      <td>-9.9200</td>
      <td>-34.0000</td>
      <td>9.8800</td>
      <td>-17.9100</td>
      <td>-3.4500</td>
      <td>-34.0000</td>
      <td>9.8800</td>
      <td>sender</td>
      <td>False</td>
    </tr>
    <tr>
      <th>18</th>
      <td>vi</td>
      <td>diff: lifestyle - interests</td>
      <td>mean</td>
      <td>-19.0900</td>
      <td>-70.3700</td>
      <td>30.5600</td>
      <td>-32.3300</td>
      <td>-6.2500</td>
      <td>-70.3700</td>
      <td>30.5600</td>
      <td>sender</td>
      <td>False</td>
    </tr>
    <tr>
      <th>19</th>
      <td>vi</td>
      <td>ratio: lifestyle / interests</td>
      <td>mean</td>
      <td>-1.6400</td>
      <td>-17.8200</td>
      <td>3.0500</td>
      <td>-7.5300</td>
      <td>-0.2700</td>
      <td>-17.8200</td>
      <td>3.0500</td>
      <td>sender</td>
      <td>False</td>
    </tr>
  </tbody>
</table>
</div>



```python
# Wykres z zapisanych liczb (reports/h1/rebase/*.csv): styl można zmieniać bez przeliczania.
# (Image zaimportowany w pierwszej komórce)

plot_tbl = pd.read_csv(REBASE_DIR / "dictionary_ratio_plot_data.csv")
note = (REBASE_DIR / "dictionary_ratio_plot_note.txt").read_text(encoding="utf-8").strip()
fig_path = h1_rebase.plot_dictionary_sensitivity(
    plot_tbl, REBASE_DIR / "dictionary_sensitivity.png", note=note
)
display(Image(filename=str(fig_path)))
```



![png](h1-hypothesis-rendered_files/h1-hypothesis-rendered_42_0.png)



**Dekompozycja: który tag odpowiada za zmianę.** Jeden refit (pooled logit, te same kontrole) na każdą pojedynczą decyzję przesuniętą względem v0 (kategoria jednego tagu, jedno scalenie, grupy nadpisań A, wszystkie zmiany B, wszystkie scalenia i całość = v1).
`delta_dll_*` = zmiana średniego ΔLL bloku względem v0 (ΔΔLL). Tylko liczby, bez interpretacji mechanizmu. Tagi `healthy_food`, `marketing_social`, `tech_it` mają w v0 i v1 tę samą kategorię (`unclear`), więc ich przesunięcie wynosi 0 z konstrukcji.


```python
dec = pd.read_csv(REBASE_DIR / "decomposition.csv")
display(dec.drop(columns=["ratio_v0"]).round(3))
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
      <th>shift</th>
      <th>note</th>
      <th>delta_dll_age</th>
      <th>delta_dll_interests</th>
      <th>delta_dll_lifestyle</th>
      <th>share_interests_changed</th>
      <th>share_lifestyle_tags_changed</th>
      <th>share_conflict_changed</th>
      <th>ratio</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>0</th>
      <td>cooking</td>
      <td>hobby → lifestyle</td>
      <td>-0.2190</td>
      <td>7.8110</td>
      <td>-3.8150</td>
      <td>0.4340</td>
      <td>0.0610</td>
      <td>0.0000</td>
      <td>1.7800</td>
    </tr>
    <tr>
      <th>1</th>
      <td>instruments</td>
      <td>hobby → lifestyle</td>
      <td>0.1050</td>
      <td>2.4900</td>
      <td>-0.1170</td>
      <td>0.0720</td>
      <td>0.0010</td>
      <td>0.0000</td>
      <td>2.5820</td>
    </tr>
    <tr>
      <th>2</th>
      <td>vanlife</td>
      <td>hobby → lifestyle</td>
      <td>-0.0690</td>
      <td>-0.2590</td>
      <td>0.0650</td>
      <td>0.0060</td>
      <td>0.0000</td>
      <td>0.0000</td>
      <td>3.1150</td>
    </tr>
    <tr>
      <th>3</th>
      <td>long_talks</td>
      <td>unclear → lifestyle</td>
      <td>0.1910</td>
      <td>-2.8700</td>
      <td>1.6690</td>
      <td>0.1620</td>
      <td>0.0070</td>
      <td>0.0000</td>
      <td>3.9960</td>
    </tr>
    <tr>
      <th>4</th>
      <td>city_breaks</td>
      <td>hobby → unclear</td>
      <td>0.0000</td>
      <td>0.0000</td>
      <td>0.0000</td>
      <td>0.0000</td>
      <td>0.0000</td>
      <td>0.0000</td>
      <td>3.0520</td>
    </tr>
    <tr>
      <th>5</th>
      <td>healthy_food</td>
      <td>unclear → unclear (bez różnicy względem v0)</td>
      <td>0.0000</td>
      <td>0.0000</td>
      <td>0.0000</td>
      <td>0.0000</td>
      <td>NaN</td>
      <td>NaN</td>
      <td>NaN</td>
    </tr>
    <tr>
      <th>6</th>
      <td>marketing_social</td>
      <td>unclear → unclear (bez różnicy względem v0)</td>
      <td>0.0000</td>
      <td>0.0000</td>
      <td>0.0000</td>
      <td>0.0000</td>
      <td>NaN</td>
      <td>NaN</td>
      <td>NaN</td>
    </tr>
    <tr>
      <th>7</th>
      <td>tech_it</td>
      <td>unclear → unclear (bez różnicy względem v0)</td>
      <td>0.0000</td>
      <td>0.0000</td>
      <td>0.0000</td>
      <td>0.0000</td>
      <td>NaN</td>
      <td>NaN</td>
      <td>NaN</td>
    </tr>
    <tr>
      <th>8</th>
      <td>quiet_evenings → likes_calm</td>
      <td>scalenie</td>
      <td>0.0840</td>
      <td>-0.1840</td>
      <td>-3.8620</td>
      <td>0.0000</td>
      <td>0.0150</td>
      <td>0.0000</td>
      <td>2.8120</td>
    </tr>
    <tr>
      <th>9</th>
      <td>peace_and_quite → likes_calm</td>
      <td>scalenie</td>
      <td>0.0160</td>
      <td>0.0040</td>
      <td>-0.0840</td>
      <td>0.0000</td>
      <td>0.0020</td>
      <td>0.0010</td>
      <td>3.0460</td>
    </tr>
    <tr>
      <th>10</th>
      <td>silence_after_22 → likes_calm</td>
      <td>scalenie</td>
      <td>0.2950</td>
      <td>-0.0850</td>
      <td>-2.3860</td>
      <td>0.0000</td>
      <td>0.0250</td>
      <td>0.0000</td>
      <td>2.8990</td>
    </tr>
    <tr>
      <th>11</th>
      <td>going_out_friends → often_out</td>
      <td>scalenie</td>
      <td>-0.0490</td>
      <td>-0.1840</td>
      <td>-3.2680</td>
      <td>0.0000</td>
      <td>0.0630</td>
      <td>0.0000</td>
      <td>2.8550</td>
    </tr>
    <tr>
      <th>12</th>
      <td>often_outside → often_out</td>
      <td>scalenie</td>
      <td>0.0000</td>
      <td>0.0000</td>
      <td>0.0000</td>
      <td>0.0000</td>
      <td>0.0000</td>
      <td>0.0000</td>
      <td>3.0520</td>
    </tr>
    <tr>
      <th>13</th>
      <td>A: biznes/startupy → bussiness (3 surowe)</td>
      <td>mapowanie surowych tagów</td>
      <td>0.0000</td>
      <td>0.0000</td>
      <td>0.0000</td>
      <td>0.0410</td>
      <td>0.0000</td>
      <td>0.0000</td>
      <td>3.0520</td>
    </tr>
    <tr>
      <th>14</th>
      <td>A: „Lubię spokój” → likes_calm</td>
      <td>mapowanie surowych tagów</td>
      <td>0.0150</td>
      <td>0.0040</td>
      <td>-0.0710</td>
      <td>0.0000</td>
      <td>0.0020</td>
      <td>0.0010</td>
      <td>3.0460</td>
    </tr>
    <tr>
      <th>15</th>
      <td>A: 4 surowe tagi bez wpisu → active_sport, wor...</td>
      <td>mapowanie surowych tagów</td>
      <td>0.0040</td>
      <td>0.0410</td>
      <td>0.0100</td>
      <td>0.0000</td>
      <td>0.0000</td>
      <td>0.0000</td>
      <td>3.0440</td>
    </tr>
    <tr>
      <th>16</th>
      <td>A: wszystkie 8 nadpisań</td>
      <td>mapowanie surowych tagów</td>
      <td>0.0190</td>
      <td>0.0460</td>
      <td>-0.0610</td>
      <td>0.0410</td>
      <td>0.0020</td>
      <td>0.0010</td>
      <td>3.0380</td>
    </tr>
    <tr>
      <th>17</th>
      <td>B: wszystkie zmiany kategorii (5)</td>
      <td>kategorie</td>
      <td>0.2160</td>
      <td>9.6210</td>
      <td>-1.9980</td>
      <td>0.5450</td>
      <td>0.0680</td>
      <td>0.0000</td>
      <td>1.7200</td>
    </tr>
    <tr>
      <th>18</th>
      <td>scalenia: wszystkie 5</td>
      <td>scalenia</td>
      <td>0.3200</td>
      <td>-0.4110</td>
      <td>-8.4100</td>
      <td>0.0000</td>
      <td>0.1040</td>
      <td>0.0010</td>
      <td>2.5230</td>
    </tr>
    <tr>
      <th>19</th>
      <td>v1 = A + B + scalenia</td>
      <td>wszystko</td>
      <td>0.5820</td>
      <td>9.1630</td>
      <td>-9.9230</td>
      <td>0.5660</td>
      <td>0.1660</td>
      <td>0.0010</td>
      <td>1.4110</td>
    </tr>
  </tbody>
</table>
</div>


## 9c. Anomalia D15: skąd ~52% swipe'ów z konfliktem tagów (Z1)

Szczegóły: `docs/h1/d15-conflict-investigation.md`. Wniosek: **prawdziwa prewalencja, nie błąd** (odsetek konfliktów jest równy odsetkowi oczekiwanemu przy niezależności stron: permutacja tagów odbiorców). Kod zmiennej nie został zmieniony.
Poniżej: odsetek na próbie v1 liczony tu na żywo oraz rozkład po pięciu grupach polaryzacji z `reports/h1/d15_prevalence.json`.


```python
d15 = json.loads(Path("../reports/h1/d15_prevalence.json").read_text(encoding="utf-8"))[
    "v1_candidate_vi"
]
live = h1.prepare_h1_sample(df)["lifestyle_tag_conflict"].mean()
assert abs(live - d15["conflict_rate_h1_sample"]) < 1e-12
base_any = d15["independence_baseline"]["any"]
print(
    f"Konflikt D15 na próbie H1 (v1): {live:.4f}; przy niezależności stron: "
    f"{base_any['perm_mean']:.4f} [{base_any['perm_lo']:.4f}; {base_any['perm_hi']:.4f}]"
)
grp = pd.DataFrame(d15["by_group"])
grp["niezależność"] = [d15["independence_baseline"][str(g)]["perm_mean"] for g in grp["group"]]
display(
    grp[
        [
            "group",
            "pos",
            "neg",
            "n_conflicts",
            "conflict_rate",
            "niezależność",
            "sender_any_tag",
            "receiver_any_tag",
        ]
    ].round(4)
)
```

    Konflikt D15 na próbie H1 (v1): 0.5241; przy niezależności stron: 0.5251 [0.5227; 0.5273]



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
      <th>group</th>
      <th>pos</th>
      <th>neg</th>
      <th>n_conflicts</th>
      <th>conflict_rate</th>
      <th>niezależność</th>
      <th>sender_any_tag</th>
      <th>receiver_any_tag</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>0</th>
      <td>0</td>
      <td>smoker</td>
      <td>non_smoker</td>
      <td>15931</td>
      <td>0.1718</td>
      <td>0.1747</td>
      <td>0.6375</td>
      <td>0.6213</td>
    </tr>
    <tr>
      <th>1</th>
      <td>1</td>
      <td>early_bird</td>
      <td>night_owl</td>
      <td>4062</td>
      <td>0.0438</td>
      <td>0.0450</td>
      <td>0.3437</td>
      <td>0.3539</td>
    </tr>
    <tr>
      <th>2</th>
      <td>2</td>
      <td>extrovert</td>
      <td>introvert</td>
      <td>12844</td>
      <td>0.1385</td>
      <td>0.1387</td>
      <td>0.5163</td>
      <td>0.5279</td>
    </tr>
    <tr>
      <th>3</th>
      <td>3</td>
      <td>no_pets</td>
      <td>animals,cat_person,dog_person</td>
      <td>5945</td>
      <td>0.0641</td>
      <td>0.0631</td>
      <td>0.4346</td>
      <td>0.4436</td>
    </tr>
    <tr>
      <th>4</th>
      <td>4</td>
      <td>chill_at_home,likes_calm,mostly_home</td>
      <td>likes_parties,music_nonstop</td>
      <td>25674</td>
      <td>0.2768</td>
      <td>0.2772</td>
      <td>0.6856</td>
      <td>0.6711</td>
    </tr>
    <tr>
      <th>5</th>
      <td>any</td>
      <td></td>
      <td></td>
      <td>48615</td>
      <td>0.5241</td>
      <td>0.5251</td>
      <td>0.9654</td>
      <td>0.9664</td>
    </tr>
  </tbody>
</table>
</div>


## 9d. Tabela v0 → v1: każda raportowana liczba z CI

Wszystko liczone od zera na v0 i v1 tym samym kodem i ziarnem 42 (`scripts/h1_rebase_run.py`); estymata [95% CI]. Bez CI: liczności, odsetki i p-wartości. `section` odsyła do tablicy dowodów.


```python
rep = pd.read_csv(REBASE_DIR / "v0_v1_reported_numbers.csv")


def cell(est, lo, hi):
    if pd.isna(est):
        return ""
    return f"{est:.4g} [{lo:.4g}; {hi:.4g}]" if not pd.isna(lo) else f"{est:.4g}"


rep["v0"] = [
    cell(a, b, c)
    for a, b, c in zip(rep["estimate_v0"], rep["ci_low_v0"], rep["ci_high_v0"], strict=True)
]
rep["v1"] = [
    cell(a, b, c)
    for a, b, c in zip(rep["estimate_v1"], rep["ci_low_v1"], rep["ci_high_v1"], strict=True)
]
pd.set_option("display.max_rows", 400)
pd.set_option("display.max_colwidth", 80)
display(rep[["section", "quantity", "v0", "v1"]])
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
      <th>section</th>
      <th>quantity</th>
      <th>v0</th>
      <th>v1</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>0</th>
      <td>CV poziomy</td>
      <td>AUC (średnia z 5 foldów): age_interests</td>
      <td>0.6423</td>
      <td>0.6431</td>
    </tr>
    <tr>
      <th>1</th>
      <td>CV poziomy</td>
      <td>AUC (średnia z 5 foldów): controls</td>
      <td>0.616</td>
      <td>0.616</td>
    </tr>
    <tr>
      <th>2</th>
      <td>CV poziomy</td>
      <td>AUC (średnia z 5 foldów): full</td>
      <td>0.6432</td>
      <td>0.643</td>
    </tr>
    <tr>
      <th>3</th>
      <td>CV poziomy</td>
      <td>auc (OOF, zbiorczo): age</td>
      <td>0.6384 [0.6082; 0.6689]</td>
      <td>0.6384 [0.6082; 0.6689]</td>
    </tr>
    <tr>
      <th>4</th>
      <td>CV poziomy</td>
      <td>auc (OOF, zbiorczo): age_interests</td>
      <td>0.6386 [0.6093; 0.6689]</td>
      <td>0.6395 [0.6103; 0.6695]</td>
    </tr>
    <tr>
      <th>5</th>
      <td>CV poziomy</td>
      <td>auc (OOF, zbiorczo): controls</td>
      <td>0.6051 [0.5763; 0.6349]</td>
      <td>0.6051 [0.5763; 0.6349]</td>
    </tr>
    <tr>
      <th>6</th>
      <td>CV poziomy</td>
      <td>auc (OOF, zbiorczo): full</td>
      <td>0.6403 [0.6107; 0.6694]</td>
      <td>0.6402 [0.6109; 0.6689]</td>
    </tr>
    <tr>
      <th>7</th>
      <td>CV poziomy</td>
      <td>auc (OOF, zbiorczo): interests</td>
      <td>0.6088 [0.5811; 0.6365]</td>
      <td>0.6118 [0.5849; 0.6384]</td>
    </tr>
    <tr>
      <th>8</th>
      <td>CV poziomy</td>
      <td>auc (OOF, zbiorczo): lifestyle</td>
      <td>0.6163 [0.5887; 0.6438]</td>
      <td>0.615 [0.5877; 0.6423]</td>
    </tr>
    <tr>
      <th>9</th>
      <td>CV poziomy</td>
      <td>auc_pr (OOF, zbiorczo): age</td>
      <td>0.3018 [0.2566; 0.3497]</td>
      <td>0.3018 [0.2566; 0.3497]</td>
    </tr>
    <tr>
      <th>10</th>
      <td>CV poziomy</td>
      <td>auc_pr (OOF, zbiorczo): age_interests</td>
      <td>0.302 [0.256; 0.3477]</td>
      <td>0.3011 [0.2554; 0.3466]</td>
    </tr>
    <tr>
      <th>11</th>
      <td>CV poziomy</td>
      <td>auc_pr (OOF, zbiorczo): controls</td>
      <td>0.2653 [0.2323; 0.3016]</td>
      <td>0.2653 [0.2323; 0.3016]</td>
    </tr>
    <tr>
      <th>12</th>
      <td>CV poziomy</td>
      <td>auc_pr (OOF, zbiorczo): full</td>
      <td>0.2999 [0.2564; 0.3438]</td>
      <td>0.2988 [0.2559; 0.3417]</td>
    </tr>
    <tr>
      <th>13</th>
      <td>CV poziomy</td>
      <td>auc_pr (OOF, zbiorczo): interests</td>
      <td>0.2684 [0.2347; 0.3043]</td>
      <td>0.2691 [0.2353; 0.3053]</td>
    </tr>
    <tr>
      <th>14</th>
      <td>CV poziomy</td>
      <td>auc_pr (OOF, zbiorczo): lifestyle</td>
      <td>0.2711 [0.2375; 0.3062]</td>
      <td>0.2702 [0.2367; 0.305]</td>
    </tr>
    <tr>
      <th>15</th>
      <td>CV poziomy</td>
      <td>logloss (OOF, zbiorczo): age</td>
      <td>0.4884 [0.4606; 0.5193]</td>
      <td>0.4884 [0.4606; 0.5193]</td>
    </tr>
    <tr>
      <th>16</th>
      <td>CV poziomy</td>
      <td>logloss (OOF, zbiorczo): age_interests</td>
      <td>0.4885 [0.4605; 0.5194]</td>
      <td>0.4885 [0.4605; 0.5194]</td>
    </tr>
    <tr>
      <th>17</th>
      <td>CV poziomy</td>
      <td>logloss (OOF, zbiorczo): controls</td>
      <td>0.4937 [0.4666; 0.5252]</td>
      <td>0.4937 [0.4666; 0.5252]</td>
    </tr>
    <tr>
      <th>18</th>
      <td>CV poziomy</td>
      <td>logloss (OOF, zbiorczo): full</td>
      <td>0.4886 [0.4603; 0.5195]</td>
      <td>0.4887 [0.4605; 0.5198]</td>
    </tr>
    <tr>
      <th>19</th>
      <td>CV poziomy</td>
      <td>logloss (OOF, zbiorczo): interests</td>
      <td>0.4938 [0.4665; 0.5253]</td>
      <td>0.4937 [0.4666; 0.525]</td>
    </tr>
    <tr>
      <th>20</th>
      <td>CV poziomy</td>
      <td>logloss (OOF, zbiorczo): lifestyle</td>
      <td>0.4938 [0.4664; 0.525]</td>
      <td>0.494 [0.4665; 0.5252]</td>
    </tr>
    <tr>
      <th>21</th>
      <td>E1</td>
      <td>n swipe'ów (próba główna)</td>
      <td>9.275e+04</td>
      <td>9.275e+04</td>
    </tr>
    <tr>
      <th>22</th>
      <td>E1</td>
      <td>nadawcy</td>
      <td>1525</td>
      <td>1525</td>
    </tr>
    <tr>
      <th>23</th>
      <td>E1</td>
      <td>odbiorcy</td>
      <td>1354</td>
      <td>1354</td>
    </tr>
    <tr>
      <th>24</th>
      <td>E1</td>
      <td>odsetek prawych</td>
      <td>0.2071</td>
      <td>0.2071</td>
    </tr>
    <tr>
      <th>25</th>
      <td>E10</td>
      <td>brak pola alcohol u którejkolwiek strony</td>
      <td>0.9208</td>
      <td>0.9208</td>
    </tr>
    <tr>
      <th>26</th>
      <td>E10</td>
      <td>brak pola cleanliness u którejkolwiek strony</td>
      <td>0.01572</td>
      <td>0.01572</td>
    </tr>
    <tr>
      <th>27</th>
      <td>E10</td>
      <td>brak pola daily_routine u którejkolwiek strony</td>
      <td>0.6657</td>
      <td>0.6657</td>
    </tr>
    <tr>
      <th>28</th>
      <td>E10</td>
      <td>brak pola lifestyle u którejkolwiek strony</td>
      <td>0.8295</td>
      <td>0.8295</td>
    </tr>
    <tr>
      <th>29</th>
      <td>E10</td>
      <td>brak pola noise_level u którejkolwiek strony</td>
      <td>0.01599</td>
      <td>0.01599</td>
    </tr>
    <tr>
      <th>30</th>
      <td>E10</td>
      <td>brak pola smoking u którejkolwiek strony</td>
      <td>0.4747</td>
      <td>0.4747</td>
    </tr>
    <tr>
      <th>31</th>
      <td>E10</td>
      <td>brak pola work_from_home u którejkolwiek strony</td>
      <td>0.8725</td>
      <td>0.8725</td>
    </tr>
    <tr>
      <th>32</th>
      <td>E2</td>
      <td>ΔLL age [first]</td>
      <td>538.2 [343.2; 922.6]</td>
      <td>538.2 [343.2; 922.6]</td>
    </tr>
    <tr>
      <th>33</th>
      <td>E2</td>
      <td>ΔLL age [last]</td>
      <td>528.3 [336.6; 907.4]</td>
      <td>529.5 [339.4; 908.1]</td>
    </tr>
    <tr>
      <th>34</th>
      <td>E2</td>
      <td>ΔLL age [mean]</td>
      <td>533.2 [340.2; 915]</td>
      <td>533.8 [341.8; 915.4]</td>
    </tr>
    <tr>
      <th>35</th>
      <td>E2</td>
      <td>ΔLL age+interests [first]</td>
      <td>549.2 [361.8; 948.8]</td>
      <td>559.1 [371.5; 958.5]</td>
    </tr>
    <tr>
      <th>36</th>
      <td>E2</td>
      <td>ΔLL age+interests [last]</td>
      <td>545 [357.8; 940.1]</td>
      <td>554.4 [368.7; 953.7]</td>
    </tr>
    <tr>
      <th>37</th>
      <td>E2</td>
      <td>ΔLL age+interests [mean]</td>
      <td>547.1 [360.6; 943.5]</td>
      <td>556.8 [370.4; 953.4]</td>
    </tr>
    <tr>
      <th>38</th>
      <td>E2</td>
      <td>ΔLL interests [first]</td>
      <td>14.44 [2.16; 104.9]</td>
      <td>23.36 [4.163; 118]</td>
    </tr>
    <tr>
      <th>39</th>
      <td>E2</td>
      <td>ΔLL interests [last]</td>
      <td>13.5 [1.743; 99.04]</td>
      <td>22.99 [3.615; 115.8]</td>
    </tr>
    <tr>
      <th>40</th>
      <td>E2</td>
      <td>ΔLL interests [mean]</td>
      <td>13.93 [2.313; 101.4]</td>
      <td>23.09 [4.085; 116.7]</td>
    </tr>
    <tr>
      <th>41</th>
      <td>E2</td>
      <td>ΔLL lifestyle [first]</td>
      <td>44.65 [11.97; 138.9]</td>
      <td>35.01 [8.932; 125.7]</td>
    </tr>
    <tr>
      <th>42</th>
      <td>E2</td>
      <td>ΔLL lifestyle [last]</td>
      <td>40.46 [10.38; 129.4]</td>
      <td>30.33 [7.611; 114.1]</td>
    </tr>
    <tr>
      <th>43</th>
      <td>E2</td>
      <td>ΔLL lifestyle [mean]</td>
      <td>42.51 [10.97; 135.9]</td>
      <td>32.59 [8.872; 118.4]</td>
    </tr>
    <tr>
      <th>44</th>
      <td>E3</td>
      <td>ΔΔLL styl życia − age [first]</td>
      <td>-493.6 [-848.6; -274.5]</td>
      <td>-503.2 [-858.3; -283]</td>
    </tr>
    <tr>
      <th>45</th>
      <td>E3</td>
      <td>ΔΔLL styl życia − age [last]</td>
      <td>-487.8 [-845.8; -273.3]</td>
      <td>-499.2 [-855.9; -276.8]</td>
    </tr>
    <tr>
      <th>46</th>
      <td>E3</td>
      <td>ΔΔLL styl życia − age [mean]</td>
      <td>-490.7 [-847.2; -273.1]</td>
      <td>-501.2 [-857.1; -278]</td>
    </tr>
    <tr>
      <th>47</th>
      <td>E3</td>
      <td>ΔΔLL styl życia − age+interests [first]</td>
      <td>-504.5 [-883.4; -300.8]</td>
      <td>-524.1 [-905.6; -323.4]</td>
    </tr>
    <tr>
      <th>48</th>
      <td>E3</td>
      <td>ΔΔLL styl życia − age+interests [last]</td>
      <td>-504.5 [-883.4; -300.8]</td>
      <td>-524.1 [-905.6; -323.4]</td>
    </tr>
    <tr>
      <th>49</th>
      <td>E3</td>
      <td>ΔΔLL styl życia − age+interests [mean]</td>
      <td>-504.6 [-883.1; -300.8]</td>
      <td>-524.2 [-905.7; -323.6]</td>
    </tr>
    <tr>
      <th>50</th>
      <td>E3</td>
      <td>ΔΔLL styl życia − interests [first]</td>
      <td>30.21 [-63.27; 118.5]</td>
      <td>11.65 [-77.42; 95.42]</td>
    </tr>
    <tr>
      <th>51</th>
      <td>E3</td>
      <td>ΔΔLL styl życia − interests [last]</td>
      <td>26.96 [-59.28; 106.4]</td>
      <td>7.34 [-81.4; 83]</td>
    </tr>
    <tr>
      <th>52</th>
      <td>E3</td>
      <td>ΔΔLL styl życia − interests [mean]</td>
      <td>28.58 [-62.04; 112.5]</td>
      <td>9.496 [-78.17; 88.93]</td>
    </tr>
    <tr>
      <th>53</th>
      <td>E4/E5</td>
      <td>CV auc [first]: gain: lifestyle</td>
      <td>0.01118 [0.004799; 0.01768]</td>
      <td>0.00987 [0.003624; 0.01643]</td>
    </tr>
    <tr>
      <th>54</th>
      <td>E4/E5</td>
      <td>CV auc [first]: lifestyle - age</td>
      <td>-0.02212 [-0.03308; -0.01091]</td>
      <td>-0.02342 [-0.03448; -0.01169]</td>
    </tr>
    <tr>
      <th>55</th>
      <td>E4/E5</td>
      <td>CV auc [first]: lifestyle - age+interests</td>
      <td>-0.02235 [-0.03304; -0.01169]</td>
      <td>-0.02448 [-0.03526; -0.01331]</td>
    </tr>
    <tr>
      <th>56</th>
      <td>E4/E5</td>
      <td>CV auc [first]: lifestyle - interests</td>
      <td>0.007543 [0.001718; 0.01374]</td>
      <td>0.003186 [-0.003287; 0.009331]</td>
    </tr>
    <tr>
      <th>57</th>
      <td>E4/E5</td>
      <td>CV auc [last]: gain: lifestyle</td>
      <td>0.001674 [-0.0007653; 0.004033]</td>
      <td>0.0006906 [-0.001519; 0.002958]</td>
    </tr>
    <tr>
      <th>58</th>
      <td>E4/E5</td>
      <td>CV auc [last]: lifestyle - age</td>
      <td>-0.02154 [-0.0323; -0.01082]</td>
      <td>-0.02238 [-0.03308; -0.01149]</td>
    </tr>
    <tr>
      <th>59</th>
      <td>E4/E5</td>
      <td>CV auc [last]: lifestyle - age+interests</td>
      <td>-0.02235 [-0.03304; -0.01169]</td>
      <td>-0.02448 [-0.03526; -0.01331]</td>
    </tr>
    <tr>
      <th>60</th>
      <td>E4/E5</td>
      <td>CV auc [last]: lifestyle - interests</td>
      <td>0.001986 [-0.0009357; 0.004929]</td>
      <td>0.0005274 [-0.002647; 0.003485]</td>
    </tr>
    <tr>
      <th>61</th>
      <td>E4/E5</td>
      <td>CV auc_pr [first]: gain: lifestyle</td>
      <td>0.005714 [-0.002656; 0.01126]</td>
      <td>0.00484 [-0.003363; 0.01066]</td>
    </tr>
    <tr>
      <th>62</th>
      <td>E4/E5</td>
      <td>CV auc_pr [first]: lifestyle - age</td>
      <td>-0.03077 [-0.0506; -0.01651]</td>
      <td>-0.03164 [-0.05207; -0.01672]</td>
    </tr>
    <tr>
      <th>63</th>
      <td>E4/E5</td>
      <td>CV auc_pr [first]: lifestyle - age+interests</td>
      <td>-0.03096 [-0.04884; -0.01655]</td>
      <td>-0.03088 [-0.0485; -0.01721]</td>
    </tr>
    <tr>
      <th>64</th>
      <td>E4/E5</td>
      <td>CV auc_pr [first]: lifestyle - interests</td>
      <td>0.0027 [-0.004011; 0.008622]</td>
      <td>0.001087 [-0.005048; 0.006922]</td>
    </tr>
    <tr>
      <th>65</th>
      <td>E4/E5</td>
      <td>CV auc_pr [last]: gain: lifestyle</td>
      <td>-0.002076 [-0.006624; 0.001398]</td>
      <td>-0.002241 [-0.00625; 0.001162]</td>
    </tr>
    <tr>
      <th>66</th>
      <td>E4/E5</td>
      <td>CV auc_pr [last]: lifestyle - age</td>
      <td>-0.03037 [-0.04938; -0.01569]</td>
      <td>-0.03017 [-0.04932; -0.01568]</td>
    </tr>
    <tr>
      <th>67</th>
      <td>E4/E5</td>
      <td>CV auc_pr [last]: lifestyle - age+interests</td>
      <td>-0.03096 [-0.04884; -0.01655]</td>
      <td>-0.03088 [-0.0485; -0.01721]</td>
    </tr>
    <tr>
      <th>68</th>
      <td>E4/E5</td>
      <td>CV auc_pr [last]: lifestyle - interests</td>
      <td>-0.00193 [-0.006909; 0.002419]</td>
      <td>-0.001227 [-0.005973; 0.002896]</td>
    </tr>
    <tr>
      <th>69</th>
      <td>E4/E5</td>
      <td>CV logloss [first]: gain: lifestyle</td>
      <td>-7.68e-05 [-0.0007642; 0.0005984]</td>
      <td>-0.0002394 [-0.0008879; 0.0003833]</td>
    </tr>
    <tr>
      <th>70</th>
      <td>E4/E5</td>
      <td>CV logloss [first]: lifestyle - age</td>
      <td>-0.005383 [-0.008694; -0.002179]</td>
      <td>-0.005545 [-0.008974; -0.002268]</td>
    </tr>
    <tr>
      <th>71</th>
      <td>E4/E5</td>
      <td>CV logloss [first]: lifestyle - age+interests</td>
      <td>-0.005255 [-0.008542; -0.002022]</td>
      <td>-0.005501 [-0.008729; -0.002395]</td>
    </tr>
    <tr>
      <th>72</th>
      <td>E4/E5</td>
      <td>CV logloss [first]: lifestyle - interests</td>
      <td>8.616e-06 [-0.000806; 0.0008055]</td>
      <td>-0.0002332 [-0.001054; 0.0005658]</td>
    </tr>
    <tr>
      <th>73</th>
      <td>E4/E5</td>
      <td>CV logloss [last]: gain: lifestyle</td>
      <td>-4.974e-05 [-0.0006644; 0.0005612]</td>
      <td>-0.0002164 [-0.0008317; 0.000361]</td>
    </tr>
    <tr>
      <th>74</th>
      <td>E4/E5</td>
      <td>CV logloss [last]: lifestyle - age</td>
      <td>-0.00529 [-0.00861; -0.002112]</td>
      <td>-0.005466 [-0.008923; -0.002194]</td>
    </tr>
    <tr>
      <th>75</th>
      <td>E4/E5</td>
      <td>CV logloss [last]: lifestyle - age+interests</td>
      <td>-0.005255 [-0.008542; -0.002022]</td>
      <td>-0.005501 [-0.008729; -0.002395]</td>
    </tr>
    <tr>
      <th>76</th>
      <td>E4/E5</td>
      <td>CV logloss [last]: lifestyle - interests</td>
      <td>1.729e-05 [-0.0006866; 0.0007308]</td>
      <td>-0.0002245 [-0.0009984; 0.0004856]</td>
    </tr>
    <tr>
      <th>77</th>
      <td>E6</td>
      <td>wiek OR: older_by_1</td>
      <td>0.621 [0.5656; 0.6817]</td>
      <td>0.621 [0.5656; 0.6817]</td>
    </tr>
    <tr>
      <th>78</th>
      <td>E6</td>
      <td>wiek OR: older_by_2plus</td>
      <td>0.3542 [0.2921; 0.4295]</td>
      <td>0.3542 [0.2921; 0.4295]</td>
    </tr>
    <tr>
      <th>79</th>
      <td>E6</td>
      <td>wiek OR: younger_by_1</td>
      <td>0.9728 [0.8677; 1.091]</td>
      <td>0.9728 [0.8677; 1.091]</td>
    </tr>
    <tr>
      <th>80</th>
      <td>E7</td>
      <td>zainteresowania idf: left</td>
      <td>0.05604 [0.05313; 0.05871]</td>
      <td>0.0537 [0.05093; 0.05635]</td>
    </tr>
    <tr>
      <th>81</th>
      <td>E7</td>
      <td>zainteresowania idf: right</td>
      <td>0.05979 [0.05431; 0.065]</td>
      <td>0.05794 [0.05268; 0.06275]</td>
    </tr>
    <tr>
      <th>82</th>
      <td>E7</td>
      <td>zainteresowania idf: right_minus_left</td>
      <td>0.003754 [-0.00114; 0.008896]</td>
      <td>0.00424 [-0.0004849; 0.009342]</td>
    </tr>
    <tr>
      <th>83</th>
      <td>E7</td>
      <td>zainteresowania plain: left</td>
      <td>0.0654 [0.0621; 0.06868]</td>
      <td>0.06184 [0.05847; 0.06508]</td>
    </tr>
    <tr>
      <th>84</th>
      <td>E7</td>
      <td>zainteresowania plain: right</td>
      <td>0.0694 [0.06299; 0.0758]</td>
      <td>0.0667 [0.06064; 0.07236]</td>
    </tr>
    <tr>
      <th>85</th>
      <td>E7</td>
      <td>zainteresowania plain: right_minus_left</td>
      <td>0.004001 [-0.002056; 0.01013]</td>
      <td>0.004861 [-0.0008269; 0.01079]</td>
    </tr>
    <tr>
      <th>86</th>
      <td>E8</td>
      <td>pole alcohol: p po Holmie</td>
      <td>1</td>
      <td>1</td>
    </tr>
    <tr>
      <th>87</th>
      <td>E8</td>
      <td>pole cleanliness: p po Holmie</td>
      <td>0.5697</td>
      <td>0.5638</td>
    </tr>
    <tr>
      <th>88</th>
      <td>E8</td>
      <td>pole daily_routine: p po Holmie</td>
      <td>1</td>
      <td>1</td>
    </tr>
    <tr>
      <th>89</th>
      <td>E8</td>
      <td>pole lifestyle: p po Holmie</td>
      <td>1</td>
      <td>1</td>
    </tr>
    <tr>
      <th>90</th>
      <td>E8</td>
      <td>pole noise_level: p po Holmie</td>
      <td>1</td>
      <td>1</td>
    </tr>
    <tr>
      <th>91</th>
      <td>E8</td>
      <td>pole smoking: p po Holmie</td>
      <td>1</td>
      <td>1</td>
    </tr>
    <tr>
      <th>92</th>
      <td>E8</td>
      <td>pole work_from_home: p po Holmie</td>
      <td>1</td>
      <td>1</td>
    </tr>
    <tr>
      <th>93</th>
      <td>E9</td>
      <td>palenie OR: both_missing</td>
      <td>0.7315 [0.5154; 1.038]</td>
      <td>0.7315 [0.5157; 1.038]</td>
    </tr>
    <tr>
      <th>94</th>
      <td>E9</td>
      <td>palenie OR: nonsmoker_to_user</td>
      <td>0.8598 [0.776; 0.9526]</td>
      <td>0.8605 [0.7769; 0.9531]</td>
    </tr>
    <tr>
      <th>95</th>
      <td>E9</td>
      <td>palenie OR: one_missing</td>
      <td>0.8333 [0.6991; 0.9931]</td>
      <td>0.833 [0.6991; 0.9925]</td>
    </tr>
    <tr>
      <th>96</th>
      <td>E9</td>
      <td>palenie OR: user_to_nonsmoker</td>
      <td>0.9361 [0.6813; 1.286]</td>
      <td>0.9343 [0.6796; 1.284]</td>
    </tr>
    <tr>
      <th>97</th>
      <td>E9</td>
      <td>palenie OR: user_vs_other_user</td>
      <td>1.042 [0.751; 1.446]</td>
      <td>1.039 [0.7483; 1.443]</td>
    </tr>
    <tr>
      <th>98</th>
      <td>E9</td>
      <td>palenie: test symetrii (p)</td>
      <td>0.646</td>
      <td>0.6567</td>
    </tr>
    <tr>
      <th>99</th>
      <td>Z4</td>
      <td>stosunek ΔLL styl życia / zainteresowania [last]</td>
      <td>2.997 [0.249; 31.92]</td>
      <td>1.319 [0.1835; 13.38]</td>
    </tr>
    <tr>
      <th>100</th>
      <td>Z4</td>
      <td>stosunek ΔLL styl życia / zainteresowania [mean]</td>
      <td>3.052 [0.2651; 26.03]</td>
      <td>1.411 [0.1752; 13.18]</td>
    </tr>
    <tr>
      <th>101</th>
      <td>Z4</td>
      <td>udział bloku age w sumie ΔLL</td>
      <td>0.9043 [0.7319; 0.9562]</td>
      <td>0.9055 [0.7082; 0.9597]</td>
    </tr>
    <tr>
      <th>102</th>
      <td>Z4</td>
      <td>udział bloku interests w sumie ΔLL</td>
      <td>0.02362 [0.003597; 0.1599]</td>
      <td>0.03917 [0.00632; 0.1923]</td>
    </tr>
    <tr>
      <th>103</th>
      <td>Z4</td>
      <td>udział bloku lifestyle w sumie ΔLL</td>
      <td>0.07209 [0.01945; 0.1936]</td>
      <td>0.05528 [0.01439; 0.1731]</td>
    </tr>
    <tr>
      <th>104</th>
      <td>model pełny</td>
      <td>OR age_band_diff</td>
      <td>0.7861 [0.7193; 0.859]</td>
      <td>0.7859 [0.7191; 0.8588]</td>
    </tr>
    <tr>
      <th>105</th>
      <td>model pełny</td>
      <td>OR age_band_diff_abs</td>
      <td>0.7466 [0.6237; 0.8938]</td>
      <td>0.7459 [0.6231; 0.8928]</td>
    </tr>
    <tr>
      <th>106</th>
      <td>model pełny</td>
      <td>OR interests_count_diff_abs</td>
      <td>1.012 [0.9772; 1.048]</td>
      <td>1.026 [0.9885; 1.065]</td>
    </tr>
    <tr>
      <th>107</th>
      <td>model pełny</td>
      <td>OR interests_jaccard</td>
      <td>0.7493 [0.2742; 2.047]</td>
      <td>0.8075 [0.3263; 1.998]</td>
    </tr>
    <tr>
      <th>108</th>
      <td>model pełny</td>
      <td>OR interests_shared_n</td>
      <td>1.117 [0.8867; 1.406]</td>
      <td>1.131 [0.8877; 1.44]</td>
    </tr>
    <tr>
      <th>109</th>
      <td>model pełny</td>
      <td>OR lifestyle_agree_ratio</td>
      <td>1.066 [0.875; 1.299]</td>
      <td>1.073 [0.8817; 1.306]</td>
    </tr>
    <tr>
      <th>110</th>
      <td>model pełny</td>
      <td>OR lifestyle_shared_tags_n</td>
      <td>1.068 [1.007; 1.133]</td>
      <td>1.052 [0.993; 1.115]</td>
    </tr>
    <tr>
      <th>111</th>
      <td>model pełny</td>
      <td>OR lifestyle_tag_conflict</td>
      <td>0.9458 [0.8523; 1.049]</td>
      <td>0.95 [0.8556; 1.055]</td>
    </tr>
    <tr>
      <th>112</th>
      <td>model pełny</td>
      <td>OR same_band</td>
      <td>0.7756 [0.564; 1.066]</td>
      <td>0.7752 [0.5639; 1.066]</td>
    </tr>
    <tr>
      <th>113</th>
      <td>tasowanie</td>
      <td>ΔLL stylu życia (obserwowane)</td>
      <td>40.46</td>
      <td>30.33</td>
    </tr>
    <tr>
      <th>114</th>
      <td>tasowanie</td>
      <td>ΔLL stylu życia (tasowanie odbiorców, średnia i 95% pasmo)</td>
      <td>5.104 [0.3887; 15.63]</td>
      <td>5.073 [0.3773; 14.73]</td>
    </tr>
  </tbody>
</table>
</div>


## 10. Walidacja instrumentu: normalizacja i klasyfikacja tagów (Z9)

Walidacja względem człowieka została wykonana jako **jeden recenzent, jedna runda** (`docs/tag-validation/decisions.md`; wynik rundy 1, nie w pełni ślepy, bez testu powtórnego): zadanie A (mapowanie surowy → kanoniczny, n = 128) zgodność 96,1%, κ 0,960 [0,928; 0,984]; zadanie B (kategorie, n = 68) zgodność agenta 86,8%, κ 0,756 [0,632; 0,868], zgodność ważona 92,3% przy regule ≥ 95% i κ ≥ 0,70, czyli reguła niespełniona, więc **kategorie pochodzą z decyzji końcowych** (v1). Te wartości pochodzą z pliku decyzji człowieka, nie z obliczeń w tym notebooku. Nie ma zgodności między wieloma recenzentami; κ dotyczy zgodności agenta z jednym recenzentem.
Wpływ decyzji na H1 jest w sekcji 9b (słownik) i w `reports/tag-validation/impact.md` (różnice punktowe, bez CI).


```python
prop = pd.read_csv("../docs/tag_category_proposal.csv")
n_tags = len(prop)
n_agree = int((prop["proposed_category_claude"] == prop["proposed_category_gemini"]).sum())
print(
    f"Propozycje kategorii Claude vs Gemini: zgodne dla {n_agree} z {n_tags} tagów"
    f" ({n_agree / n_tags:.1%}); to NIE jest walidacja względem zbioru wzorcowego człowieka."
)
```

    Propozycje kategorii Claude vs Gemini: zgodne dla 58 z 68 tagów (85.3%); to NIE jest walidacja względem zbioru wzorcowego człowieka.


## 11. Wniosek (po rebase na kontrakt v1)

Liczby w nawiasach odsyłają do **tablicy dowodów E1–E14** poniżej; każda liczba ma w notebooku odpowiednik (sekcje 6.4b, 9, 9b–9d) i w tabeli v0 → v1 (sekcja 9d). Badamy **prawy swipe w aplikacji**, nie faktyczny najem (D1, G9); wyniki opisują związki w obserwowanej ekspozycji (G1), bez interpretacji przyczynowej.
Dane: kontrakt v1 (końcowe decyzje walidacji tagów); wyniki na v0 (mapowanie agenta) podajemy obok. Wszystko poniżej o słowniku tagów jest `post hoc (walidacja tagów)`.

### Werdykt: H1 niepotwierdzona. Demografia wygrywa, deklarowane dopasowanie dodaje niewiele

Kryterium z karty wymaga, by przyrost po dodaniu stylu życia był **większy** niż po dodaniu wieku i zainteresowań, z CI różnicy bez zera. Jest odwrotnie: ΔΔLL (styl życia − wiek+zainteresowania) = −524,1 [−905,6; −323,4] na v1 (−504,5 [−883,4; −300,8] na v0; konserwatywne 95% CI, E3). Tak samo dla każdej definicji przyrostu (pierwszy / ostatni / średnia po kolejnościach) i **poza próbą**: w CV po nadawcach sparowane różnice przyrostów (styl życia − wiek+zainteresowania) są ujemne dla logloss (−0,0055 [−0,0087; −0,0024]), AUC (−0,0245 [−0,0353; −0,0133]) i AUC-PR (−0,0309 [−0,0485; −0,0172]; E4). We wszystkich 12 scenariuszach wrażliwości na v1: ΔLL stylu życia (ostatni) 22,1–54,1, ΔLL wieku+zainteresowań 357–901; różnica styl życia − wiek+zainteresowania jest ujemna i jej konserwatywne CI nie obejmuje zera w 12 z 12 scenariuszy (największa górna granica CI −131,1) (E11).

„Demografia” to tu wiek (blok wieku) wraz z kontrolami płci i miasta, „deklarowane dopasowanie” to styl życia i zainteresowania. Udział wieku w sumie ΔLL wynosi 90,6% [70,8; 96,0] na v1 (90,4% [73,2; 95,6] na v0) i 89,3–90,6% we wszystkich pięciu wariantach słownika (E12).

### Co niesie sygnał

1. **Wiek.** Średni ΔLL po 6 kolejnościach na v1: wiek 533,8 [341,8; 915,4], styl życia 32,6 [8,9; 118,4], zainteresowania 23,1 [4,1; 116,7] (v0: 533,2 [340,2; 915,0] / 42,5 [11,0; 135,9] / 13,9 [2,3; 101,4]; E2; przedziały to percentyle bootstrapu klastrowego przyrostów, szerokie i asymetryczne, patrz Q15). Różnica styl życia − wiek: −499,2 [−855,9; −276,8] (E3).
2. **Styl życia vs zainteresowania: nierozstrzygnięte i zależne od klasyfikacji tagów.** Stosunek ΔLL stylu życia do zainteresowań wynosi 3,05 [0,27; 26,03] na v0, 1,71 [0,22; 14,86] dla konsensusu A + B i 1,41 [0,18; 13,18] na v1 (E12): punktowo spada ze 3,05 do 1,4–1,7, ale przedziały obejmują 1 w każdym wariancie, a zmiana v1 − v0 ma przedział obejmujący zero po losowaniu nadawców (−1,64 (po nadawcach [−17,82; 3,05], po odbiorcach [−7,53; −0,27]); konserwatywnie bierzemy szerszy). Różnica ΔLL stylu życia − zainteresowania: 7,3 [−81,4; 83,0] na v1 (27,0 [−59,3; 106,4] na v0): znak dodatni, ale CI obejmuje zero w każdym wariancie słownika (E3, E12). W CV jedyny dotąd wynik na korzyść stylu życia nad zainteresowaniami, AUC jako blok *pierwszy*, wynosił na v0 0,0075 [0,0017; 0,0137], a na v1 0,0032 [−0,0033; 0,0093] (CI obejmuje zero), czyli **nie przetrwał zmiany klasyfikacji**. Nie traktujemy go jako wsparcia dla H1.
3. **Styl życia: słaby sygnał, bez mierzalnego zysku poza próbą.** Test tasowania odbiorców: ΔLL 30,3 wobec 5,1 [0,4; 14,7] z permutacji (p na poziomie minimum rozdzielczości 1/501). Jako ostatni blok nie poprawia CV: AUC 0,0007 [−0,0015; 0,0030], logloss −0,0002 [−0,0008; 0,0004], AUC-PR −0,0022 [−0,0063; 0,0012] (E5). Żadne z 7 pól nie przechodzi korekty Holma (najmniejsze p po Holmie 0,56, `cleanliness`; E8). Palenie: niepalący → użytkownik OR 0,86 [0,78; 0,95], asymetrii kierunkowej nie wykazano (p = 0,66; E9; eksploracyjnie).
4. **Wiek to kierunek, nie podobieństwo** (bez zmian względem v0; wiek nie zależy od słownika tagów): odbiorca młodszy o 1 pasmo OR 0,97 [0,87; 1,09], starszy o 1 0,62 [0,57; 0,68], starszy o 2 lub więcej 0,35 [0,29; 0,43] (E6); sama zgodność pasma OR 0,78 [0,56; 1,07].
5. **Zainteresowania.** Różnica średniego Jaccarda prawe − lewe: 0,0049 [−0,0008; 0,0108] na v1 (0,0040 [−0,0021; 0,0101] na v0); IDF-Jaccard 0,0042 [−0,0005; 0,0093]. CI po nadawcach obejmuje zero w obu wariantach (E7).

### Wrażliwość na słownik tagów

Klasyfikacja hobby/styl życia pochodzi od **jednego recenzenta** (nie w pełni ślepego, bez testu powtórnego; zadanie B: κ 0,756 [0,632; 0,868] względem agenta, reguła prereg niespełniona, więc użyto decyzji końcowych; `docs/tag-validation/decisions.md`). Granica hobby/styl życia wpływa na wynik porównania bloków:
- Dekompozycja (ΔΔLL względem v0, średni ΔLL bloku; E13): przesunięcie `cooking` do stylu życia zmienia ΔLL zainteresowań o 7,81 i stylu życia o −3,81; `instruments` 2,49 / −0,12; `long_talks` −2,87 / 1,67; `vanlife` −0,26 / 0,07; `city_breaks`, `healthy_food`, `marketing_social`, `tech_it` 0 (ta sama kategoria co w v0, w kodzie `unclear` trafia do zainteresowań jak hobby). Wszystkie scalenia razem: zainteresowania −0,41, styl życia −8,41; mapowanie surowych tagów (A) razem: 0,05 / −0,06.
- Zmiana v1 − v0 w średnim ΔLL (parami, CI po nadawcach i po odbiorcach): zainteresowania 9,2 (po nadawcach [−24,6; 54,4], po odbiorcach [1,0; 17,9]); styl życia −9,9 (po nadawcach [−34,0; 9,9], po odbiorcach [−17,9; −3,5]). Po losowaniu odbiorców zmiana jest wyraźna, po losowaniu nadawców nie; konserwatywnie (szerszy przedział) **nie rozstrzygamy**, czy zmiana jest istotna.
- **Wniosek o wieku jest od słownika niezależny**: udział wieku w ΔLL 89,3–90,6% w każdym wariancie, a kryterium H1 (CI różnicy przyrostów styl życia − wiek+zainteresowania) ma ten sam znak i wyklucza zero w każdym wariancie (E12).
- **Anomalia D15 (Z1):** odsetek swipe'ów z konfliktem tagów to 52,4% na v1 (52,3% na v0); jest to **prawdziwa prewalencja**, równa poziomowi oczekiwanemu przy niezależności stron (52,5%), więc kod zmiennej nie został zmieniony, a wpływu poprawki na blok stylu życia nie ma (E14). W kodzie są pięć grup polaryzacji; sama definicja konfliktu (np. grupa palenia dubluje pole `smoking`) czeka na decyzję zespołu (Q13).
- Scenariusze diagnostyczne z zastępczym kodem pola `lifestyle` uzupełnianym z `often_out` (Z5 walidacji tagów) to **założenie, nie dane**; nie są podstawą żadnego wniosku.

### Zastrzeżenia

- **Rozdzielczość pomiaru.** Pola stylu życia mają 74–81% braków na poziomie profili (G14; dotyczy 5 z 7 pól). Na poziomie par odsetek swipe'ów z brakiem u którejkolwiek strony to 47–92% dla tych pól (E10), a `cleanliness` i `noise_level` (ok. 2%) mogą być wartościami domyślnymi (P6). Wiek jest kompletny, ale gruby (4 pasma). Słaby przyrost stylu życia nie dowodzi, że styl życia nie ma znaczenia, a jedynie że **ten pomiar** niewiele dodaje.
- **Widoczność cech (hipoteza niezweryfikowana).** Możliwe, że wiek jest dla użytkowników bardziej widoczny niż pola stylu życia; dane tego nie rozstrzygają (brak zdjęć, G5; widoczność pól i tagów to pytanie do dostawcy, karta 2.2).
- **Słownik tagów: jeden recenzent**, nie w pełni ślepy, bez testu powtórnego; porównanie stylu życia z zainteresowaniami zależy od granicy hobby/styl życia (patrz wyżej).
- **Próba i ekspozycja.** 92 754 swipe'ów (1525 nadawców, 1354 odbiorców; E1); feed może zawężać wariancję zmiennych (G1); 65% wyświetlanych profili to pasmo 18-20 (G13); wąska, studencka próba (G6).
- **Specyfikacja zmieniona po obejrzeniu wyników** (audyt: kontrole, wiek) i **analizy słownika po obejrzeniu wyników walidacji tagów**: stopnie swobody badacza; raportujemy wszystkie warianty.
- **Techniczne:** ΔLL na poziomie swipe'a zakłada niezależność i zawyża dowód; CI przyrostów ΔLL to percentyle bootstrapu bez korekty obciążenia (Q15); CI w CV są warunkowe na dopasowanych modelach foldów; brak modelu z efektami losowymi; 963 swipe'y bez żadnego wspólnie znanego pola stylu życia wypadają z modelu.

### Co jest konfirmacyjne, a co eksploracyjne

| Analiza | Status | Uwaga |
|---|---|---|
| Kryterium H1: CI różnicy przyrostów ΔLL, obie kolejności, bootstrap po nadawcach i odbiorcach | **konfirmacyjna** (karta 4, H1; D16) | specyfikacja kontroli poprawiona po audycie (post hoc); przeliczone na v1 |
| CV po użytkownikach: logloss, AUC, AUC-PR, sparowane różnice | **konfirmacyjna** (karta 3.3; D18) | CI warunkowe na dopasowanych modelach foldów; B = 1000 |
| Test tasowania stylu życia odbiorców | konfirmacyjna (null baseline z zasad kursu) | |
| Scenariusze D6, D7, G6; `\|Δ\|²`; IDF-Jaccard; baseline losowych par | pre-rejestrowana wrażliwość (A6, karta 3.2, 4) | |
| `sex_pair` zamiast `same_sex`; `spec_old`; efekty stałe pasma nadawcy; kontrola sufitu 9 tagów | **post hoc (audyt)** | wszystkie raportowane |
| Rozkład na 3 bloki (Shapley), ΔLL/df, ΔAIC; kierunek wieku | **eksploracyjna / post hoc (audyt)** | |
| Analiza per pole, kierunek palenia, Holm | **eksploracyjna** (drugorzędna, D16) | Holm tylko na 7 testów pól |
| Kontrakt v1 (decyzje walidacji tagów); wrażliwość na słownik z CI; stosunek styl życia / zainteresowania; dekompozycja tagów; 12 scenariuszy z CI; CI dla przyrostów bloków | **post hoc (walidacja tagów)** | wszystko z Z3–Z4 tego rebase; nie jest potwierdzeniem H1 |
| Anomalia D15 (prewalencja konfliktu) | **post hoc (walidacja tagów)** | diagnostyka, bez zmiany zmiennej |

### Tablica dowodów


```python
# Tablica dowodów: każdy wniosek z sekcji 11 ma tu odpowiadającą mu liczbę z przedziałem lub p.
def ci(lo, hi, nd=2):
    return f"[{lo:.{nd}f}; {hi:.{nd}f}]"


def get(tbl, **kw):
    m = np.ones(len(tbl), bool)
    for k, v in kw.items():
        m &= (tbl[k] == v).to_numpy()
    return tbl[m].iloc[0]


inc_i = inc.set_index("block")


def r_last(c):
    return get(diff_ci, definition="last", contrast=c)


def cvl(metric, c, d="last"):
    return get(cv_diff, metric=metric, definition=d, contrast=c)


pooled = age_res["pooled"].set_index("term")
fields = field_res["fields"].set_index("field")
smk = field_res["smoking_direction"].set_index("level")
ps = perm_plain["summary"].set_index("group")
sens_idx = sens_df.set_index("scenariusz")

rows = []


def add(eid, claim, value, interval, note=""):
    rows.append(
        {"id": eid, "twierdzenie": claim, "liczba": value, "CI / p": interval, "uwaga": note}
    )


add(
    "E1",
    "Próba główna H1",
    f"{h1_res['data_len']:,} swipe'ów",
    "",
    f"{int(funnel.iloc[-1]['senders'])} nadawców, {int(funnel.iloc[-1]['receivers'])} odbiorców",
)
for b, lab in [("age", "wiek"), ("interests", "zainteresowania"), ("lifestyle", "styl życia")]:
    add(
        "E2",
        f"Średni ΔLL bloku: {lab}",
        f"{inc_i.loc[b, 'dll_mean']:.1f}",
        "",
        f"dLL/df {inc_i.loc[b, 'dll_mean_per_df']:.1f}; naiwne (bez klastrowania)",
    )
for c in ["lifestyle - age+interests", "lifestyle - age", "lifestyle - interests"]:
    r = r_last(c)
    add(
        "E3",
        f"ΔΔLL (ostatni): {c}",
        f"{r['estimate']:.1f}",
        ci(r["ci_low_conservative"], r["ci_high_conservative"], 1),
        f"szerszy: {r['wider_is']}; wyklucza 0: {bool(r['excludes_zero_conservative'])}",
    )
for metric in ["logloss", "auc", "auc_pr"]:
    r = cvl(metric, "lifestyle - age+interests")
    add(
        "E4",
        f"CV, różnica przyrostów (ostatni), {metric}: styl życia − wiek+zainteresowania",
        f"{r['estimate']:.4f}",
        ci(r["ci_low"], r["ci_high"], 4),
        "dodatnia = styl życia lepszy",
    )
for metric in ["logloss", "auc", "auc_pr"]:
    r = cvl(metric, "gain: lifestyle")
    add(
        "E5",
        f"CV, przyrost stylu życia jako ostatniego bloku, {metric}",
        f"{r['estimate']:.4f}",
        ci(r["ci_low"], r["ci_high"], 4),
        "dodatnia = poprawa",
    )
for t in ["younger_by_1", "older_by_1", "older_by_2plus"]:
    add(
        "E6",
        f"Wiek, OR względem tego samego pasma: {t}",
        f"{pooled.loc[t, 'or']:.2f}",
        ci(pooled.loc[t, "ci_low"], pooled.loc[t, "ci_high"]),
        "FE pasma nadawcy; SE po nadawcy",
    )
r = ps.loc["right_minus_left"]
add(
    "E7",
    "Hobby: Jaccard prawych − lewych (obserwowane)",
    f"{r['observed']:.4f}",
    ci(r["obs_ci_low"], r["obs_ci_high"], 4),
    f"baseline permutacji: {r['perm_mean']:.4f} {ci(r['perm_lo'], r['perm_hi'], 4)};"
    f" CI klastrowane obejmuje 0: {bool(r['obs_ci_low'] <= 0 <= r['obs_ci_high'])}",
)
r = perm_idf["summary"].set_index("group").loc["right_minus_left"]
add(
    "E7",
    "Hobby (IDF-Jaccard): prawe − lewe",
    f"{r['observed']:.4f}",
    ci(r["obs_ci_low"], r["obs_ci_high"], 4),
    f"baseline: {r['perm_mean']:.4f}",
)
add(
    "E8",
    "Styl życia per pole: najmniejsze p po Holmie",
    f"{fields['p_holm'].min():.3f}",
    "",
    f"pole: {fields['p_holm'].idxmin()};"
    f" liczba pól z p_holm < 0.05: {(fields['p_holm'] < 0.05).sum()} z 7",
)
r = smk.loc["nonsmoker_to_user"]
add(
    "E9",
    "Palenie: niepalący → użytkownik, OR",
    f"{r['or']:.2f}",
    ci(r["ci_low"], r["ci_high"]),
    f"test symetrii p = {field_res['smoking_asymmetry_p']:.2f}",
)
miss = {
    f: float((df[f"lsf_{f}"].isin(["one_missing", "both_missing"])).mean())
    for f in [
        "daily_routine",
        "lifestyle",
        "work_from_home",
        "smoking",
        "alcohol",
        "cleanliness",
        "noise_level",
    ]
}
add(
    "E10",
    "Rozdzielczość pomiaru: udział swipe'ów z brakiem pola u którejkolwiek strony"
    " (min–max po polach)",
    f"{min(miss.values()):.0%}–{max(miss.values()):.0%}",
    "",
    "; ".join(f"{k} {v:.0%}" for k, v in miss.items()),
)
sc = sens_idx["delta_ll_lifestyle"]
add(
    "E11",
    "Wrażliwość: zakres ΔLL stylu życia (ostatni) po 12 scenariuszach",
    f"{sc.min():.1f}–{sc.max():.1f}",
    "",
    "zakres ΔLL wieku+zainteresowań:"
    f" {sens_idx['delta_ll_interests'].min():.0f}–{sens_idx['delta_ll_interests'].max():.0f}",
)

pd.set_option("display.max_colwidth", 140)

# --- dodatek v1 (post hoc: walidacja tagów): liczby z reports/h1/rebase (jak w 9b-9d)
dict_tbl = pd.read_csv(REBASE_DIR / "dictionary_sensitivity.csv").set_index("scenario")
rq = "ratio: lifestyle / interests [mean]"
for k, lab in [("i", "v0"), ("ii", "A+B"), ("vi", "v1")]:
    r = dict_tbl.loc[k]
    add(
        "E12",
        f"Stosunek ΔLL styl życia / zainteresowania, słownik {lab}",
        f"{r[rq]:.2f}",
        ci(r[rq + " lo"], r[rq + " hi"], 2),
        f"udział wieku w ΔLL {r['share: age [mean]']:.1%}",
    )
for k, lab in [("i", "v0"), ("vi", "v1")]:
    r = dict_tbl.loc[k]
    add(
        "E12",
        f"ΔΔLL styl życia − zainteresowania (ostatni), {lab}",
        f"{r['diff: lifestyle - interests [last]']:.1f}",
        ci(
            r["diff: lifestyle - interests [last] lo"],
            r["diff: lifestyle - interests [last] hi"],
            1,
        ),
        "znak dodatni, CI obejmuje 0",
    )
chg_t = pd.read_csv(REBASE_DIR / "dictionary_change_vs_v0.csv")
r = chg_t[
    (chg_t["scenario"] == "vi")
    & (chg_t["definition"] == "mean")
    & (chg_t["quantity"] == "dll: interests")
].iloc[0]
add(
    "E13",
    "Zmiana ΔLL zainteresowań v1 − v0 (parami)",
    f"{r['estimate']:.1f}",
    ci(r["ci_low"], r["ci_high"], 1),
    f"po nadawcach {ci(r['ci_low_sender'], r['ci_high_sender'], 1)}; po odbiorcach {ci(r['ci_low_receiver'], r['ci_high_receiver'], 1)}",  # noqa: E501
)
dec_t = pd.read_csv(REBASE_DIR / "decomposition.csv").set_index("shift")
add(
    "E13",
    "Dekompozycja: `cooking` hobby → styl życia, ΔΔLL zainteresowań / stylu życia",
    f"{dec_t.loc['cooking', 'delta_dll_interests']:.2f} / {dec_t.loc['cooking', 'delta_dll_lifestyle']:.2f}",  # noqa: E501
    "",
    "jeden refit, bez CI (punktowo)",
)
d15_t = json.loads(Path("../reports/h1/d15_prevalence.json").read_text(encoding="utf-8"))[
    "v1_candidate_vi"
]
b = d15_t["independence_baseline"]["any"]
add(
    "E14",
    "Konflikt D15: odsetek swipe'ów (próba H1, v1) vs przy niezależności stron",
    f"{d15_t['conflict_rate_h1_sample']:.4f}",
    f"{b['perm_mean']:.4f} {ci(b['perm_lo'], b['perm_hi'], 4)}",
    "prawdziwa prewalencja, nie błąd",
)
evidence = pd.DataFrame(rows)
display(evidence)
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
      <th>id</th>
      <th>twierdzenie</th>
      <th>liczba</th>
      <th>CI / p</th>
      <th>uwaga</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>0</th>
      <td>E1</td>
      <td>Próba główna H1</td>
      <td>92,754 swipe'ów</td>
      <td></td>
      <td>1525 nadawców, 1354 odbiorców</td>
    </tr>
    <tr>
      <th>1</th>
      <td>E2</td>
      <td>Średni ΔLL bloku: wiek</td>
      <td>533.8</td>
      <td></td>
      <td>dLL/df 177.9; naiwne (bez klastrowania)</td>
    </tr>
    <tr>
      <th>2</th>
      <td>E2</td>
      <td>Średni ΔLL bloku: zainteresowania</td>
      <td>23.1</td>
      <td></td>
      <td>dLL/df 7.7; naiwne (bez klastrowania)</td>
    </tr>
    <tr>
      <th>3</th>
      <td>E2</td>
      <td>Średni ΔLL bloku: styl życia</td>
      <td>32.6</td>
      <td></td>
      <td>dLL/df 10.9; naiwne (bez klastrowania)</td>
    </tr>
    <tr>
      <th>4</th>
      <td>E3</td>
      <td>ΔΔLL (ostatni): lifestyle - age+interests</td>
      <td>-524.1</td>
      <td>[-905.6; -323.4]</td>
      <td>szerszy: sender; wyklucza 0: True</td>
    </tr>
    <tr>
      <th>5</th>
      <td>E3</td>
      <td>ΔΔLL (ostatni): lifestyle - age</td>
      <td>-499.2</td>
      <td>[-855.9; -276.8]</td>
      <td>szerszy: sender; wyklucza 0: True</td>
    </tr>
    <tr>
      <th>6</th>
      <td>E3</td>
      <td>ΔΔLL (ostatni): lifestyle - interests</td>
      <td>7.3</td>
      <td>[-81.4; 83.0]</td>
      <td>szerszy: sender; wyklucza 0: False</td>
    </tr>
    <tr>
      <th>7</th>
      <td>E4</td>
      <td>CV, różnica przyrostów (ostatni), logloss: styl życia − wiek+zainteresowania</td>
      <td>-0.0055</td>
      <td>[-0.0087; -0.0024]</td>
      <td>dodatnia = styl życia lepszy</td>
    </tr>
    <tr>
      <th>8</th>
      <td>E4</td>
      <td>CV, różnica przyrostów (ostatni), auc: styl życia − wiek+zainteresowania</td>
      <td>-0.0245</td>
      <td>[-0.0353; -0.0133]</td>
      <td>dodatnia = styl życia lepszy</td>
    </tr>
    <tr>
      <th>9</th>
      <td>E4</td>
      <td>CV, różnica przyrostów (ostatni), auc_pr: styl życia − wiek+zainteresowania</td>
      <td>-0.0309</td>
      <td>[-0.0485; -0.0172]</td>
      <td>dodatnia = styl życia lepszy</td>
    </tr>
    <tr>
      <th>10</th>
      <td>E5</td>
      <td>CV, przyrost stylu życia jako ostatniego bloku, logloss</td>
      <td>-0.0002</td>
      <td>[-0.0008; 0.0004]</td>
      <td>dodatnia = poprawa</td>
    </tr>
    <tr>
      <th>11</th>
      <td>E5</td>
      <td>CV, przyrost stylu życia jako ostatniego bloku, auc</td>
      <td>0.0007</td>
      <td>[-0.0015; 0.0030]</td>
      <td>dodatnia = poprawa</td>
    </tr>
    <tr>
      <th>12</th>
      <td>E5</td>
      <td>CV, przyrost stylu życia jako ostatniego bloku, auc_pr</td>
      <td>-0.0022</td>
      <td>[-0.0063; 0.0012]</td>
      <td>dodatnia = poprawa</td>
    </tr>
    <tr>
      <th>13</th>
      <td>E6</td>
      <td>Wiek, OR względem tego samego pasma: younger_by_1</td>
      <td>0.97</td>
      <td>[0.87; 1.09]</td>
      <td>FE pasma nadawcy; SE po nadawcy</td>
    </tr>
    <tr>
      <th>14</th>
      <td>E6</td>
      <td>Wiek, OR względem tego samego pasma: older_by_1</td>
      <td>0.62</td>
      <td>[0.57; 0.68]</td>
      <td>FE pasma nadawcy; SE po nadawcy</td>
    </tr>
    <tr>
      <th>15</th>
      <td>E6</td>
      <td>Wiek, OR względem tego samego pasma: older_by_2plus</td>
      <td>0.35</td>
      <td>[0.29; 0.43]</td>
      <td>FE pasma nadawcy; SE po nadawcy</td>
    </tr>
    <tr>
      <th>16</th>
      <td>E7</td>
      <td>Hobby: Jaccard prawych − lewych (obserwowane)</td>
      <td>0.0049</td>
      <td>[-0.0011; 0.0108]</td>
      <td>baseline permutacji: 0.0003 [-0.0016; 0.0020]; CI klastrowane obejmuje 0: True</td>
    </tr>
    <tr>
      <th>17</th>
      <td>E7</td>
      <td>Hobby (IDF-Jaccard): prawe − lewe</td>
      <td>0.0042</td>
      <td>[-0.0009; 0.0094]</td>
      <td>baseline: -0.0000</td>
    </tr>
    <tr>
      <th>18</th>
      <td>E8</td>
      <td>Styl życia per pole: najmniejsze p po Holmie</td>
      <td>0.564</td>
      <td></td>
      <td>pole: cleanliness; liczba pól z p_holm &lt; 0.05: 0 z 7</td>
    </tr>
    <tr>
      <th>19</th>
      <td>E9</td>
      <td>Palenie: niepalący → użytkownik, OR</td>
      <td>0.86</td>
      <td>[0.78; 0.95]</td>
      <td>test symetrii p = 0.66</td>
    </tr>
    <tr>
      <th>20</th>
      <td>E10</td>
      <td>Rozdzielczość pomiaru: udział swipe'ów z brakiem pola u którejkolwiek strony (min–max po polach)</td>
      <td>2%–92%</td>
      <td></td>
      <td>daily_routine 67%; lifestyle 83%; work_from_home 87%; smoking 47%; alcohol 92%; cleanliness 2%; noise_level 2%</td>
    </tr>
    <tr>
      <th>21</th>
      <td>E11</td>
      <td>Wrażliwość: zakres ΔLL stylu życia (ostatni) po 12 scenariuszach</td>
      <td>22.1–54.1</td>
      <td></td>
      <td>zakres ΔLL wieku+zainteresowań: 357–901</td>
    </tr>
    <tr>
      <th>22</th>
      <td>E12</td>
      <td>Stosunek ΔLL styl życia / zainteresowania, słownik v0</td>
      <td>3.05</td>
      <td>[0.27; 26.03]</td>
      <td>udział wieku w ΔLL 90.4%</td>
    </tr>
    <tr>
      <th>23</th>
      <td>E12</td>
      <td>Stosunek ΔLL styl życia / zainteresowania, słownik A+B</td>
      <td>1.71</td>
      <td>[0.22; 14.86]</td>
      <td>udział wieku w ΔLL 89.3%</td>
    </tr>
    <tr>
      <th>24</th>
      <td>E12</td>
      <td>Stosunek ΔLL styl życia / zainteresowania, słownik v1</td>
      <td>1.41</td>
      <td>[0.18; 13.18]</td>
      <td>udział wieku w ΔLL 90.6%</td>
    </tr>
    <tr>
      <th>25</th>
      <td>E12</td>
      <td>ΔΔLL styl życia − zainteresowania (ostatni), v0</td>
      <td>27.0</td>
      <td>[-59.3; 106.4]</td>
      <td>znak dodatni, CI obejmuje 0</td>
    </tr>
    <tr>
      <th>26</th>
      <td>E12</td>
      <td>ΔΔLL styl życia − zainteresowania (ostatni), v1</td>
      <td>7.3</td>
      <td>[-81.4; 83.0]</td>
      <td>znak dodatni, CI obejmuje 0</td>
    </tr>
    <tr>
      <th>27</th>
      <td>E13</td>
      <td>Zmiana ΔLL zainteresowań v1 − v0 (parami)</td>
      <td>9.2</td>
      <td>[-24.6; 54.4]</td>
      <td>po nadawcach [-24.6; 54.4]; po odbiorcach [1.0; 17.9]</td>
    </tr>
    <tr>
      <th>28</th>
      <td>E13</td>
      <td>Dekompozycja: `cooking` hobby → styl życia, ΔΔLL zainteresowań / stylu życia</td>
      <td>7.81 / -3.81</td>
      <td></td>
      <td>jeden refit, bez CI (punktowo)</td>
    </tr>
    <tr>
      <th>29</th>
      <td>E14</td>
      <td>Konflikt D15: odsetek swipe'ów (próba H1, v1) vs przy niezależności stron</td>
      <td>0.5241</td>
      <td>0.5251 [0.5227; 0.5273]</td>
      <td>prawdziwa prewalencja, nie błąd</td>
    </tr>
  </tbody>
</table>
</div>
