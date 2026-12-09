#
# Author: SW
# Maintainer(s): SW
# License: MIT License, Sierra Wells 2026
# ---------------------------------------------

# Clean: municipality-year grave panel
#
# Input: `input/1_import_fosas.csv` (symlink to `import/output/`),
# `hand/fosa.yaml`, `hand/municipalities_2020.yaml`
# Output: `output/1_clean_fosas.csv`

# Notes
# - Exact duplicate press rows (all in 2025) are summed like the rest. If they
#   turn out to be the same event entered twice, this double counts graves
#   (it does not change `fosa`).
# - Municipality names here come from the source files. The model uses the
#   census names (clean/output/2_clean_census.csv) instead.
# - Municipalities created after 2020 appear in years before they existed,
#   because the press file lists all municipalities for every year. They are
#   mapped to their 2020 parent in cvegeo_2020.

# ---- Imports ----

from pathlib import Path

import pandas as pd
import yaml

# ---- Read data ----

TASK = Path(__file__).resolve().parents[1]  # this script is in <task>/src/

graves_long = pd.read_csv(TASK / "input" / "1_import_fosas.csv")

with open(TASK / "hand" / "fosa.yaml") as f:
    fosa_config = yaml.safe_load(f)

with open(TASK / "hand" / "municipalities_2020.yaml") as f:
    new_municipalities = yaml.safe_load(f)["new_municipalities"]  # new code -> 2020 parent

print(f"{len(graves_long):,} rows read")

# ---- Constants ----

MIN_GRAVES = fosa_config["min_graves"]
YEARS = range(fosa_config["first_year"], fosa_config["last_year"] + 1)
KEY_COLUMNS = ["year", "id_ent", "id_mun"]
SOURCES = ["press", "state_prosecutor", "federal_prosecutor"]
OUTPUT_FILE = TASK / "output" / "1_clean_fosas.csv"

# ---- Functions ----

def drop_state_level_rows(df):
    """Drop rows whose municipality is unknown (id_mun = 0)."""
    return df[df["id_mun"] != 0]


def sum_duplicate_rows(df):
    """Sum the graves of rows with the same source, year and municipality."""
    return df.groupby(["source"] + KEY_COLUMNS, as_index=False).agg(
        nom_ent=("nom_ent", "first"),
        nom_mun=("nom_mun", "first"),
        graves=("graves", "sum"),
    )


def sources_side_by_side(df):
    """One row per municipality-year, one graves_<source> column per source."""
    # pivot() turns each source into its own column; a missing cell means
    # that source has no row for that municipality-year
    wide = df.pivot(index=KEY_COLUMNS, columns="source", values="graves")
    wide = wide[SOURCES].add_prefix("graves_")
    wide.columns.name = None
    return wide.reset_index()


def municipality_names(df):
    """One state and municipality name per code, taken from the press file."""
    # The sources spell a few names differently (e.g. "Ruiz" vs "Ruíz"); the
    # press file uses INEGI's current official names
    names = df.sort_values("source", key=lambda s: s != "press")
    return names.drop_duplicates(["id_ent", "id_mun"])[["id_ent", "id_mun", "nom_ent", "nom_mun"]]


def add_fosa(df):
    """fosa = 1 if any source reports at least MIN_GRAVES graves, else 0."""
    graves_columns = ["graves_" + source for source in SOURCES]
    # A source with no row counts as 0 graves here
    any_source = df[graves_columns].fillna(0).ge(MIN_GRAVES).any(axis=1)
    return df.assign(fosa=any_source.astype(int))


def add_cvegeo(df):
    """INEGI's 5-digit municipality code: 2 digits of state + 3 of municipality."""
    cvegeo = df["id_ent"].astype(str).str.zfill(2) + df["id_mun"].astype(str).str.zfill(3)
    return df.assign(cvegeo=cvegeo)


def add_cvegeo_2020(df):
    """Code of the 2020 municipality: the parent for municipalities created after 2020."""
    # replace() only changes the codes listed in hand/municipalities_2020.yaml
    return df.assign(cvegeo_2020=df["cvegeo"].replace(new_municipalities))

# ---- 1. Drop state-level rows ----

state_level = graves_long[graves_long["id_mun"] == 0]
print("State-level rows with graves, by source:")
print(state_level[state_level["graves"] > 0].groupby("source")["graves"].agg(["size", "sum"]))

graves_muni = drop_state_level_rows(graves_long)
graves_muni = graves_muni[graves_muni["year"].isin(YEARS)]

# ---- 2. Sum duplicate rows within a source ----

is_duplicate = graves_muni.duplicated(["source"] + KEY_COLUMNS, keep=False)
print("Duplicate rows by source and year:")
print(graves_muni[is_duplicate].groupby(["source", "year"]).size())

graves_muni = sum_duplicate_rows(graves_muni)
assert not graves_muni.duplicated(["source"] + KEY_COLUMNS).any()

# ---- 3. Sources side by side ----

municipalities_by_source = {
    source: set(zip(df["id_ent"], df["id_mun"]))
    for source, df in graves_muni.groupby("source")
}
all_municipalities = set.union(*municipalities_by_source.values())
print(f"{len(all_municipalities):,} municipalities in at least one source")
for source, municipalities in municipalities_by_source.items():
    missing = sorted(all_municipalities - municipalities)
    print(f"  missing from {source}: {len(missing)} {missing}")

panel = (
    sources_side_by_side(graves_muni)
    .merge(municipality_names(graves_muni), on=["id_ent", "id_mun"], how="left")
)
assert not panel.duplicated(KEY_COLUMNS).any()

# ---- 4. Add fosa, cvegeo and cvegeo_2020 ----

panel = add_cvegeo_2020(add_cvegeo(add_fosa(panel)))
panel = panel[
    ["cvegeo", "cvegeo_2020", "id_ent", "id_mun", "nom_ent", "nom_mun", "year"]
    + ["graves_" + source for source in SOURCES]
    + ["fosa"]
].sort_values(["cvegeo", "year"], ignore_index=True)

assert panel["fosa"].isin([0, 1]).all()
assert panel["cvegeo"].str.len().eq(5).all()
assert (panel["cvegeo"] != panel["cvegeo_2020"]).sum() == len(new_municipalities) * len(YEARS)
print(panel.head())

# Municipalities with fosa = 1, by year
print(panel.groupby("year")["fosa"].sum())

# ---- Write output ----

panel.to_csv(OUTPUT_FILE, index=False)
print(f"Wrote {len(panel):,} rows to {OUTPUT_FILE.relative_to(TASK)}")

# done.
