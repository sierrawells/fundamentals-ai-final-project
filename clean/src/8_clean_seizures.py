#
# Author: SW
# Maintainer(s): SW
# License: MIT License, Sierra Wells 2026
# ---------------------------------------------

# Clean: drug seizures (MUCD)
#
# Input: `input/antidrog_1990-2022_062023.csv`, `output/2_clean_census.csv`
# (list of 2020 municipalities), `hand/seizures.yaml`
# Output: `output/8_clean_seizures.csv`

# Notes
# - The data ends in mid-2022, so the 2018-2022 totals include only part
#   of 2022, and there is no seizure data for 2023-2025.
# - Seizures whose municipality is unknown are dropped (mostly SEMAR's
#   maritime cocaine seizures); see step 1.

# ---- Imports ----

from pathlib import Path

import pandas as pd
import yaml

# ---- Read data ----

TASK = Path(__file__).resolve().parents[1]  # this script is in <task>/src/

with open(TASK / "hand" / "seizures.yaml") as f:
    seizures_config = yaml.safe_load(f)

seizures_raw = pd.read_csv(
    TASK / "input" / seizures_config["file"],
    encoding=seizures_config["encoding"],
    low_memory=False,
)
census = pd.read_csv(TASK / "output" / "2_clean_census.csv", dtype={"cvegeo": str})

print(f"{len(seizures_raw):,} rows (municipality-months), "
      f"{seizures_raw['año'].min()}-{seizures_raw['año'].max()}")

# ---- Constants ----

DRUGS = seizures_config["drugs"]  # output column -> MUCD columns to add up
SEIZURE_COLUMNS = [column for columns in DRUGS.values() for column in columns]
YEARS = list(range(seizures_config["first_year"], seizures_config["last_year"] + 1))
OUTPUT_FILE = TASK / "output" / "8_clean_seizures.csv"

# ---- Functions ----

def add_cvegeo(df):
    """5-digit INEGI code from MUCD's numeric municipality code (e.g. 1001 -> 01001)."""
    return df.assign(cvegeo=df["cvemunicipio"].astype(int).astype(str).str.zfill(5))


def total_by_drug(df):
    """Add up the kilograms of each drug across authorities."""
    totals = df[["cvegeo", "año"]].copy()
    for output_column, mucd_columns in DRUGS.items():
        totals[output_column] = df[mucd_columns].sum(axis=1)
    return totals


def total_by_municipality(df, municipalities):
    """One total per municipality over all years, with 0 kg where nothing was seized."""
    totals = df.groupby("cvegeo")[list(DRUGS)].sum()
    return totals.reindex(municipalities, fill_value=0).reset_index()

# ---- 1. Drop seizures with unknown municipality ----

assert (seizures_raw[SEIZURE_COLUMNS] >= 0).all().all(), "Negative kilograms"
assert seizures_raw[SEIZURE_COLUMNS].notna().all().all(), "Missing kilograms"

in_years = seizures_raw[seizures_raw["año"].isin(YEARS)]
unknown = in_years["cvemunicipio"].isna()
print(f"Rows with unknown municipality ({YEARS[0]}-{YEARS[-1]}): {unknown.sum():,}")
print("Kilograms dropped with them:")
print(total_by_drug(in_years[unknown].assign(cvegeo=None)).sum(numeric_only=True).drop("año").round(1))

seizures = add_cvegeo(in_years[~unknown])
not_in_census = set(seizures["cvegeo"]) - set(census["cvegeo"])
assert not not_in_census, f"Codes not in the 2020 census: {not_in_census}"

# ---- 2–3. Total by drug and municipality ----

seizures_by_municipality = total_by_municipality(total_by_drug(seizures), census["cvegeo"])

assert len(seizures_by_municipality) == len(census)
assert seizures_by_municipality["cvegeo"].is_unique
# Nothing lost or double counted when adding up
for output_column, mucd_columns in DRUGS.items():
    assert abs(seizures_by_municipality[output_column].sum() - seizures[mucd_columns].sum().sum()) < 1e-6

# National kilograms by year, before adding up the years
print(total_by_drug(seizures).groupby("año")[list(DRUGS)].sum().round(0))

# Municipalities with any seizure of each drug, and the ones with the most cocaine
print((seizures_by_municipality[list(DRUGS)] > 0).sum())
print(seizures_by_municipality.sort_values("total_cocaine_kg", ascending=False).head())

# ---- Write output ----

seizures_by_municipality.to_csv(OUTPUT_FILE, index=False)
print(f"Wrote {len(seizures_by_municipality):,} rows to {OUTPUT_FILE.relative_to(TASK)}")

# done.
