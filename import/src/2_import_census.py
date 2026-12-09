#
# Author: SW
# Maintainer(s): SW
# License: MIT License, Sierra Wells 2026
# ---------------------------------------------

# Import: Census 2020 (ITER)
#
# Input: `input/iter_00_cpv2020_csv.zip`, `hand/census.yaml`
# Output: `output/2_import_census.csv`

# ---- Imports ----

import hashlib
import zipfile
from pathlib import Path

import pandas as pd
import yaml

# ---- Read data ----

TASK = Path(__file__).resolve().parents[1]  # this script is in <task>/src/

with open(TASK / "hand" / "census.yaml") as f:
    census_config = yaml.safe_load(f)

ZIP_PATH = TASK / "input" / census_config["zip_file"]
zip_hash = hashlib.sha256(ZIP_PATH.read_bytes()).hexdigest()
assert zip_hash == census_config["sha256"], "The zip differs from the one in hand/census.yaml"

with zipfile.ZipFile(ZIP_PATH) as zf:
    with zf.open(census_config["data_file"]) as csv_file:
        iter_raw = pd.read_csv(csv_file, dtype=str)

print(f"{len(iter_raw):,} rows, {iter_raw.shape[1]} columns")

# ---- Constants ----

MUNICIPAL_TOTAL_LOC = census_config["municipal_total_loc"]
OUTPUT_FILE = TASK / "output" / "2_import_census.csv"

# ---- Functions ----

def municipal_totals(df):
    """Keep the rows with each municipality's totals."""
    is_total_row = df["LOC"] == MUNICIPAL_TOTAL_LOC
    is_municipality = df["MUN"] != "000"  # MUN = 000 rows are state totals
    return df[is_total_row & is_municipality]

# ---- Keep municipality totals ----

iter_municipal = municipal_totals(iter_raw).reset_index(drop=True)

# One row per municipality
assert not iter_municipal.duplicated(["ENTIDAD", "MUN"]).any()
print(f"{len(iter_municipal):,} municipalities in {iter_municipal['ENTIDAD'].nunique()} states")
print(iter_municipal.iloc[:3, :10])

# ---- Write output ----

iter_municipal.to_csv(OUTPUT_FILE, index=False)
print(f"Wrote {len(iter_municipal):,} rows to {OUTPUT_FILE.relative_to(TASK)}")

# done.
