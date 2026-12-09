#
# Author: SW
# Maintainer(s): SW
# License: MIT License, Sierra Wells 2026
# ---------------------------------------------

# Clean: Census 2020 predictors
#
# Input: `input/2_import_census.csv` (symlink to `import/output/`), `hand/census.yaml`
# Output: `output/2_clean_census.csv`

# ---- Imports ----

from pathlib import Path

import pandas as pd
import yaml

# ---- Read data ----

TASK = Path(__file__).resolve().parents[1]  # this script is in <task>/src/

iter_municipal = pd.read_csv(TASK / "input" / "2_import_census.csv", dtype=str)

with open(TASK / "hand" / "census.yaml") as f:
    census_config = yaml.safe_load(f)

print(f"{len(iter_municipal):,} municipalities read")

# ---- Constants ----

VARIABLES = census_config["variables"]  # ITER mnemonic -> our name
N_MUNICIPALITIES_2020 = 2469
OUTPUT_FILE = TASK / "output" / "2_clean_census.csv"

# ---- Functions ----

def select_and_rename(df):
    """Keep the codes, names and chosen variables, with our column names."""
    columns = ["ENTIDAD", "MUN", "NOM_ENT", "NOM_MUN"] + list(VARIABLES)
    renamed = df[columns].rename(
        columns={"ENTIDAD": "id_ent", "MUN": "id_mun",
                 "NOM_ENT": "nom_ent", "NOM_MUN": "nom_mun"} | VARIABLES
    )
    return renamed


def to_numbers(df):
    """Convert the predictors to numbers; '*' and 'N/D' become NaN."""
    converted = df.copy()
    for column in VARIABLES.values():
        # errors="coerce" turns anything that is not a number into NaN
        converted[column] = pd.to_numeric(converted[column], errors="coerce")
    return converted


def add_cvegeo(df):
    """INEGI's 5-digit municipality code: 2 digits of state + 3 of municipality."""
    return df.assign(cvegeo=df["id_ent"] + df["id_mun"])

# ---- Select, convert and add cvegeo ----

# Values that are not numbers, before converting (e.g. '*' or 'N/D')
for mnemonic in VARIABLES:
    not_numeric = pd.to_numeric(iter_municipal[mnemonic], errors="coerce").isna()
    print(f"{mnemonic}: {not_numeric.sum()} non-numeric values",
          iter_municipal.loc[not_numeric, mnemonic].unique())

census = add_cvegeo(to_numbers(select_and_rename(iter_municipal)))
census["id_ent"] = census["id_ent"].astype(int)
census["id_mun"] = census["id_mun"].astype(int)
census = census[["cvegeo", "id_ent", "id_mun", "nom_ent", "nom_mun"] + list(VARIABLES.values())]

assert len(census) == N_MUNICIPALITIES_2020
assert census["cvegeo"].is_unique
print(census.describe())

# ---- Write output ----

census.to_csv(OUTPUT_FILE, index=False)
print(f"Wrote {len(census):,} rows to {OUTPUT_FILE.relative_to(TASK)}")

# done.
