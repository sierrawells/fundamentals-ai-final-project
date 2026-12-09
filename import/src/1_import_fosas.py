#
# Author: SW
# Maintainer(s): SW
# License: MIT License, Sierra Wells 2026
# ---------------------------------------------

# Import: Plataforma Ciudadana de Fosas
#
# Input: `input/bases_pcdf-2025.zip`, `hand/pcdf.yaml`
# Output: `output/1_import_fosas.csv`

# Notes
# - The site says the data covers 2006 to December 2024, but the files also
#   include 2025, which may be incomplete.

# ---- Imports ----

import hashlib
import zipfile
from pathlib import Path

import pandas as pd
import yaml

# ---- Read data ----

TASK = Path(__file__).resolve().parents[1]  # this script is in <task>/src/

with open(TASK / "hand" / "pcdf.yaml") as f:
    pcdf_config = yaml.safe_load(f)

ZIP_PATH = TASK / "input" / pcdf_config["zip_file"]
zip_hash = hashlib.sha256(ZIP_PATH.read_bytes()).hexdigest()
assert zip_hash == pcdf_config["sha256"], "The zip differs from the one in hand/pcdf.yaml"

# Read each source's csv straight from the zip
raw_sources = {}
with zipfile.ZipFile(ZIP_PATH) as zf:
    for source, file_name in pcdf_config["sources"].items():
        with zf.open(file_name) as csv_file:
            raw_sources[source] = pd.read_csv(csv_file)

for source, df in raw_sources.items():
    print(f"{source}: {df.shape[0]:,} rows, {df.shape[1]} columns")

# ---- Constants ----

GRAVES_COLUMN = pcdf_config["graves_column"]  # source -> column with the grave count
KEY_COLUMNS = ["year", "id_ent", "id_mun"]
NAME_COLUMNS = ["nom_ent", "nom_mun"]
OUTPUT_FILE = TASK / "output" / "1_import_fosas.csv"

# ---- Functions ----

def standardize_source(df, source):
    """Keep the key, names and grave count of one source, with common names."""
    graves_column = GRAVES_COLUMN[source]
    standard = df[KEY_COLUMNS + NAME_COLUMNS + [graves_column]].rename(
        columns={graves_column: "graves"}
    )
    # insert() adds the source name as the first column
    standard.insert(0, "source", source)
    return standard

# ---- Stack the three sources ----

graves_long = pd.concat(
    [standardize_source(df, source) for source, df in raw_sources.items()],
    ignore_index=True,
)

# Sanity checks: no rows lost, no missing counts, no negative counts
assert len(graves_long) == sum(len(df) for df in raw_sources.values())
assert graves_long["graves"].notna().all()
assert (graves_long["graves"] >= 0).all()

print(graves_long.head())

# Rows and municipality-years with at least one grave, by source
print(graves_long.groupby("source").agg(
    rows=("graves", "size"),
    rows_with_graves=("graves", lambda x: (x > 0).sum()),
    max_graves=("graves", "max"),
))

# ---- Write output ----

graves_long.to_csv(OUTPUT_FILE, index=False)
print(f"Wrote {len(graves_long):,} rows to {OUTPUT_FILE.relative_to(TASK)}")

# done.
