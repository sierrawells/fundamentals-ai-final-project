#
# Author: SW
# Maintainer(s): SW
# License: MIT License, Sierra Wells 2026
# ---------------------------------------------

# Clean: disappeared persons (RNPDNO)
#
# Input: `input/estados/*.json`, `output/1_clean_fosas.csv` and
# `output/2_clean_census.csv` (INEGI names and codes), `hand/disappearances.yaml`,
# `hand/municipalities_2020.yaml`
# Output: `output/9_clean_disappearances.csv`

# Notes
# - Counts are people still disappeared or not located on the scrape date
#   (2026-12-03) whose disappearance date is on or before 2024-12-31; people
#   with no disappearance date are probably left out by the date filter.
# - Names that belong to another state (e.g. "GUADALAJARA" in Durango's
#   file) are dropped; see step 2.

# ---- Imports ----

import json
import re
import unicodedata
from pathlib import Path

import pandas as pd
import yaml

# ---- Read data ----

TASK = Path(__file__).resolve().parents[1]  # this script is in <task>/src/

with open(TASK / "hand" / "disappearances.yaml") as f:
    rnpdno_config = yaml.safe_load(f)

with open(TASK / "hand" / "municipalities_2020.yaml") as f:
    new_municipalities = yaml.safe_load(f)["new_municipalities"]  # new code -> 2020 parent

# One json per state; the file name is the RNPDNO state id
state_files = {}
for path in (TASK / "input" / rnpdno_config["folder"]).glob("*.json"):
    with open(path) as f:
        state_files[path.stem] = json.load(f)

# INEGI municipality names: 2020 (census) and current (grave data)
census = pd.read_csv(TASK / "output" / "2_clean_census.csv", dtype={"cvegeo": str})
fosas = pd.read_csv(TASK / "output" / "1_clean_fosas.csv", dtype={"cvegeo": str})

print(f"{len(state_files)} json files read")

# ---- Constants ----

SKIP_FILES = rnpdno_config["skip_files"]
MEN = rnpdno_config["men"]
ALL_SEXES = rnpdno_config["all_sexes"]
UNKNOWN_NAMES = set(rnpdno_config["unknown_names"])
ABBREVIATIONS = rnpdno_config["abbreviations"]
NAME_FIXES = rnpdno_config["name_fixes"]  # state id -> {name: cvegeo}
OUTPUT_FILE = TASK / "output" / "9_clean_disappearances.csv"

# ---- Functions ----

def normalize_name(name):
    """Upper case, no accents or punctuation, abbreviations expanded."""
    # NFKD splits "É" into "E" + accent, and encode("ascii", "ignore") drops the accent
    name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    name = re.sub(r"[^A-Z0-9 ]", " ", name.upper())
    words = [ABBREVIATIONS.get(word, word) for word in name.split()]
    return " ".join(words)


def check_parameters(data, state_id):
    """Stop if a file was scraped with a different filter."""
    parameters = data["parametros"]
    assert parameters["id_estatus_victima"] == "7", state_id
    assert parameters["id_estado"] == state_id, state_id
    assert parameters["fecha_fin"] == "2024-12-31", state_id


def counts_by_name(data, state_id):
    """One row per municipality name in a state file, with total and men."""
    spatial = data["espacial"]
    assert set(spatial) == set(ALL_SEXES), spatial.keys()
    table = pd.DataFrame(spatial).fillna(0)  # rows: names; columns: sexes
    return pd.DataFrame({
        "id_ent": int(state_id),
        "rnpdno_name": table.index,
        "disappeared_total": table[ALL_SEXES].sum(axis=1).astype(int).values,
        "disappeared_men": table[MEN].astype(int).values,
    })


def inegi_name_lookup():
    """(state, normalized name) -> cvegeo, from 2020 and current INEGI names."""
    names = pd.concat([census[["cvegeo", "id_ent", "nom_mun"]],
                       fosas[["cvegeo", "id_ent", "nom_mun"]]]).drop_duplicates()
    names["key"] = names["nom_mun"].map(normalize_name)
    names = names.drop_duplicates(["cvegeo", "key"])
    # Names shared by two municipalities in one state (two in Oaxaca) cannot
    # be matched by name; they must be in hand/disappearances.yaml
    shared = names.duplicated(["id_ent", "key"], keep=False)
    names = names[~shared]
    return dict(zip(zip(names["id_ent"], names["key"]), names["cvegeo"]))


def match_cvegeo(row, lookup):
    """INEGI code for an RNPDNO name: hand fix first, then the name lookup."""
    key = normalize_name(row["rnpdno_name"])
    fixes = {normalize_name(name): code
             for name, code in NAME_FIXES.get(row["id_ent"], {}).items()}
    return fixes.get(key, lookup.get((row["id_ent"], key)))

# ---- 1. Read the state files ----

by_name = []
for state_id, data in state_files.items():
    if state_id in SKIP_FILES:
        continue
    check_parameters(data, state_id)
    by_name.append(counts_by_name(data, state_id))
by_name = pd.concat(by_name, ignore_index=True)

# The state files should add up to the national file (0.json), except for
# the unknown-state file (33.json); the spatial section can fall a little
# short of each state's total
national_total = int(state_files["0"]["totales"]["TotalGlobal"])
print(f"National total (0.json): {national_total:,}")
print(f"Sum of state files' municipal counts: {by_name['disappeared_total'].sum():,}")
print(f"Unknown-state file (33.json): {int(state_files['33']['totales']['TotalGlobal']):,}")

# ---- 2. Match names to INEGI codes ----

lookup = inegi_name_lookup()
by_name["cvegeo"] = by_name.apply(match_cvegeo, axis=1, lookup=lookup)

is_unknown = by_name["rnpdno_name"].isin(UNKNOWN_NAMES)
is_unmatched = by_name["cvegeo"].isna() & ~is_unknown

print(f"Unknown municipality: {by_name.loc[is_unknown, 'disappeared_total'].sum():,} people")
print(f"Names not in their state (dropped): {by_name.loc[is_unmatched, 'disappeared_total'].sum():,} people")
print(by_name[is_unmatched].sort_values("disappeared_total", ascending=False))

# ---- 3. Map to 2020 municipalities and fill in zeros ----

matched = by_name[by_name["cvegeo"].notna()].copy()
# replace() only changes the codes of municipalities created after 2020
matched["cvegeo"] = matched["cvegeo"].replace(new_municipalities)

disappearances = (
    matched.groupby("cvegeo")[["disappeared_total", "disappeared_men"]].sum()
    .reindex(census["cvegeo"], fill_value=0)  # every 2020 municipality
    .reset_index()
)

assert len(disappearances) == len(census)
assert set(matched["cvegeo"]) <= set(census["cvegeo"])
assert disappearances["disappeared_total"].sum() == matched["disappeared_total"].sum()
assert (disappearances["disappeared_men"] <= disappearances["disappeared_total"]).all()

print(f"{disappearances['disappeared_total'].sum():,} people in "
      f"{(disappearances['disappeared_total'] > 0).sum():,} municipalities")
print(disappearances.sort_values("disappeared_total", ascending=False).head(10))

# ---- Write output ----

disappearances.to_csv(OUTPUT_FILE, index=False)
print(f"Wrote {len(disappearances):,} rows to {OUTPUT_FILE.relative_to(TASK)}")

# done.
