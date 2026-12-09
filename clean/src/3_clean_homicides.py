#
# Author: SW
# Maintainer(s): SW
# License: MIT License, Sierra Wells 2026
# ---------------------------------------------

# Clean: homicide predictors
#
# Input: `input/3_import_homicides.csv` (symlink to `import/output/`),
# `output/2_clean_census.csv` (population), `hand/homicides.yaml`,
# `hand/municipalities_2020.yaml`
# Output: `output/3_clean_homicides.csv`

# Notes
# - Rates use the 2020 census population for every year. Yearly population
#   (e.g. CONAPO projections) would be more accurate for years far from 2020.
# - HRDAG (2017) does not say how its standard deviations were computed; here
#   they are over a rolling window of years (hand/homicides.yaml).
# - Homicides that occurred in 2025 and were registered in 2026 are missing,
#   so 2025 counts are slightly low.

# ---- Imports ----

from pathlib import Path

import pandas as pd
import yaml

# ---- Read data ----

TASK = Path(__file__).resolve().parents[1]  # this script is in <task>/src/

homicides_raw = pd.read_csv(TASK / "input" / "3_import_homicides.csv", dtype=str)
census = pd.read_csv(TASK / "output" / "2_clean_census.csv", dtype={"cvegeo": str})

with open(TASK / "hand" / "homicides.yaml") as f:
    homicides_config = yaml.safe_load(f)

with open(TASK / "hand" / "municipalities_2020.yaml") as f:
    new_municipalities = yaml.safe_load(f)["new_municipalities"]  # new code -> 2020 parent

print(f"{len(homicides_raw):,} homicides read")

# ---- Constants ----

YEARS = list(range(homicides_config["first_year"], homicides_config["last_year"] + 1))
RATE_PER = homicides_config["rate_per"]
SD_WINDOW = homicides_config["sd_window_years"]
UNKNOWN_STATE = homicides_config["unknown_state"]
UNKNOWN_MUNICIPALITY = homicides_config["unknown_municipality"]
OUTPUT_FILE = TASK / "output" / "3_clean_homicides.csv"

# ---- Functions ----

def to_numbers(df):
    """Convert codes and years to integers."""
    columns = ["ent_ocurr", "mun_ocurr", "anio_ocur"]
    return df.assign(**{column: df[column].astype(int) for column in columns})


def has_known_place_and_year(df):
    """True for homicides whose state, municipality and year are known."""
    return (
        (df["ent_ocurr"] != UNKNOWN_STATE)
        & (df["mun_ocurr"] != UNKNOWN_MUNICIPALITY)
        & df["anio_ocur"].isin(YEARS)
    )


def add_cvegeo_2020(df):
    """5-digit code of the 2020 municipality where the homicide occurred."""
    cvegeo = df["ent_ocurr"].astype(str).str.zfill(2) + df["mun_ocurr"].astype(str).str.zfill(3)
    # replace() only changes the codes of municipalities created after 2020
    return df.assign(cvegeo=cvegeo.replace(new_municipalities))


def count_by_municipality_year(df, municipalities):
    """Homicides per municipality and year, with 0 where there were none."""
    counts = df.groupby(["cvegeo", "anio_ocur"]).size().rename("homicides")
    # A complete grid: every 2020 municipality in every year
    grid = pd.MultiIndex.from_product([municipalities, YEARS], names=["cvegeo", "year"])
    counts.index.names = ["cvegeo", "year"]
    return counts.reindex(grid, fill_value=0).reset_index()


def rolling_sd(df, column):
    """Standard deviation of a column over the last SD_WINDOW years, by municipality."""
    return (
        df.groupby("cvegeo")[column]
        .rolling(SD_WINDOW, min_periods=SD_WINDOW)  # NaN until the window is full
        .std()
        .reset_index(level=0, drop=True)  # back to the original row order
    )

# ---- 1. Drop homicides with unknown place or year ----

homicides_known = to_numbers(homicides_raw)
known = has_known_place_and_year(homicides_known)

dropped = homicides_known[~known]
print(f"Dropped {len(dropped):,} of {len(homicides_known):,} homicides:")
print(f"  unknown state: {(dropped['ent_ocurr'] == UNKNOWN_STATE).sum():,}")
print(f"  unknown municipality: {(dropped['mun_ocurr'] == UNKNOWN_MUNICIPALITY).sum():,}")
print(f"  year of occurrence outside {YEARS[0]}-{YEARS[-1]} or unknown: "
      f"{(~dropped['anio_ocur'].isin(YEARS)).sum():,}")

homicides_known = homicides_known[known]

# ---- 2. Map to 2020 municipalities ----

homicides_known = add_cvegeo_2020(homicides_known)

not_in_census = set(homicides_known["cvegeo"]) - set(census["cvegeo"])
assert not not_in_census, f"Codes not in the 2020 census: {not_in_census}"

# ---- 3. Count per municipality-year ----

panel = count_by_municipality_year(homicides_known, census["cvegeo"])
assert len(panel) == len(census) * len(YEARS)
assert panel["homicides"].sum() == len(homicides_known)  # nothing lost or double counted

# Homicides per year, nationally
print(panel.groupby("year")["homicides"].sum())

# ---- 4. Add rates and standard deviations ----

panel = panel.merge(census[["cvegeo", "population"]], on="cvegeo", how="left")
panel["homicide_rate"] = panel["homicides"] / panel["population"] * RATE_PER

# Rolling windows need each municipality's years in order
panel = panel.sort_values(["cvegeo", "year"], ignore_index=True)
panel["homicides_sd"] = rolling_sd(panel, "homicides")
panel["homicide_rate_sd"] = rolling_sd(panel, "homicide_rate")

panel = panel[["cvegeo", "year", "homicides", "homicide_rate",
               "homicides_sd", "homicide_rate_sd"]]
print(panel.describe())

# ---- Write output ----

panel.to_csv(OUTPUT_FILE, index=False)
print(f"Wrote {len(panel):,} rows to {OUTPUT_FILE.relative_to(TASK)}")

# done.
