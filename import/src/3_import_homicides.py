#
# Author: SW
# Maintainer(s): SW
# License: MIT License, Sierra Wells 2026
# ---------------------------------------------

# Import: homicides from INEGI death records
#
# Input: `input/edr/*.zip` (14 files, 377 MB), `hand/edr.yaml`
# Output: `output/3_import_homicides.csv`, one row per homicide

# ---- Imports ----

import hashlib
import zipfile
from pathlib import Path

import pandas as pd
import yaml

# ---- Read data ----

TASK = Path(__file__).resolve().parents[1]  # this script is in <task>/src/

with open(TASK / "hand" / "edr.yaml") as f:
    edr_config = yaml.safe_load(f)

EDR_FOLDER = TASK / "input" / edr_config["folder"]

# ---- Constants ----

MANNER_COLUMNS = edr_config["manner_columns"]  # old and new name of the same column
HOMICIDE_CODE = edr_config["homicide_code"]
KEEP_COLUMNS = edr_config["keep_columns"]
OUTPUT_FILE = TASK / "output" / "3_import_homicides.csv"

# ---- Functions ----

def check_hash(zip_path, expected):
    """Stop if the zip is not the file recorded in hand/edr.yaml."""
    actual = hashlib.sha256(zip_path.read_bytes()).hexdigest()
    assert actual == expected, f"{zip_path.name} differs from the one in hand/edr.yaml"


def data_file_name(zf):
    """The main csv inside a yearly zip (its name changes from year to year)."""
    names = [
        name for name in zf.namelist()
        if name.startswith("conjunto_de_datos/")
        and name.lower().endswith(".csv")
        and "bitacora" not in name  # some years also include a change log
    ]
    assert len(names) == 1, names
    return names[0]


def read_homicides(zip_path):
    """Read one year's deaths and keep the homicides with place and date."""
    wanted = set(KEEP_COLUMNS) | set(MANNER_COLUMNS)
    with zipfile.ZipFile(zip_path) as zf:
        with zf.open(data_file_name(zf)) as csv_file:
            deaths = pd.read_csv(
                csv_file,
                dtype=str,
                encoding="latin-1",
                # read only the columns we need (names in lower case)
                usecols=lambda column: column.lower() in wanted,
            )
    deaths.columns = deaths.columns.str.lower()
    # Some years pad codes with tabs or spaces (e.g. "01\t"); remove them
    deaths = deaths.apply(lambda column: column.str.strip())
    # Give the manner column the same name in every year
    manner_column = [c for c in MANNER_COLUMNS if c in deaths.columns]
    assert len(manner_column) == 1, manner_column
    deaths = deaths.rename(columns={manner_column[0]: "manner"})
    homicides = deaths[deaths["manner"] == HOMICIDE_CODE]
    return homicides[KEEP_COLUMNS], len(deaths)

# ---- Read each year and keep homicides ----

yearly = []
for registration_year, file_info in edr_config["files"].items():
    zip_path = EDR_FOLDER / file_info["zip_file"]
    check_hash(zip_path, file_info["sha256"])
    homicides_year, n_deaths = read_homicides(zip_path)
    yearly.append(homicides_year)
    print(f"registered {registration_year}: {n_deaths:,} deaths, {len(homicides_year):,} homicides")

homicides = pd.concat(yearly, ignore_index=True)
print(f"Total: {len(homicides):,} homicides")

# Every homicide has a registration year that matches its file
assert homicides["anio_regis"].notna().all()
print(homicides.head())

# ---- Write output ----

homicides.to_csv(OUTPUT_FILE, index=False)
print(f"Wrote {len(homicides):,} rows to {OUTPUT_FILE.relative_to(TASK)}")

# done.
