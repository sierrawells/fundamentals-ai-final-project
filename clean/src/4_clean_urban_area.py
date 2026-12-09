#
# Author: SW
# Maintainer(s): SW
# License: MIT License, Sierra Wells 2026
# ---------------------------------------------

# Clean: share of municipal area that is urban
#
# Input: `input/4_import_urban_area_municipalities.csv` and
# `input/4_import_urban_area_localities.csv` (symlinks to `import/output/`),
# `hand/urban_area.yaml`
# Output: `output/4_clean_urban_area.csv`

# ---- Imports ----

from pathlib import Path

import pandas as pd
import yaml

# ---- Read data ----

TASK = Path(__file__).resolve().parents[1]  # this script is in <task>/src/

municipalities = pd.read_csv(TASK / "input" / "4_import_urban_area_municipalities.csv",
                             dtype={"cvegeo": str})
pieces = pd.read_csv(TASK / "input" / "4_import_urban_area_localities.csv",
                     dtype={"cvegeo": str, "locality_cvegeo": str})

with open(TASK / "hand" / "urban_area.yaml") as f:
    urban_config = yaml.safe_load(f)

# ---- Constants ----

AMBITO_COUNTED = urban_config["ambito_counted"]
OUTPUT_FILE = TASK / "output" / "4_clean_urban_area.csv"

# ---- Functions ----

def urban_area_by_municipality(pieces, municipalities):
    """Area of the counted localities in each municipality, 0 where there are none."""
    counted = pieces[pieces["AMBITO"].isin(AMBITO_COUNTED)]
    urban = counted.groupby("cvegeo")["area_km2"].sum()
    return municipalities["cvegeo"].map(urban).fillna(0)

# ---- Share of area that is urban ----

urban_area = municipalities[["cvegeo", "area_km2"]].copy()
urban_area["urban_area_km2"] = urban_area_by_municipality(pieces, municipalities)
urban_area["urban_area_pct"] = urban_area["urban_area_km2"] / urban_area["area_km2"] * 100

assert len(urban_area) == 2469 and urban_area["cvegeo"].is_unique
assert urban_area["urban_area_pct"].between(0, 100.01).all()

print(f"Counted as urban: {AMBITO_COUNTED}")
print(f"Municipalities with any urban area: {(urban_area['urban_area_km2'] > 0).sum():,}")
print(urban_area["urban_area_pct"].describe())

# The most urban municipalities
print(urban_area.merge(municipalities[["cvegeo", "nom_mun"]], on="cvegeo").sort_values(
    "urban_area_pct", ascending=False).head(10).round(1))

# ---- Write output ----

urban_area.to_csv(OUTPUT_FILE, index=False)
print(f"Wrote {len(urban_area):,} rows to {OUTPUT_FILE.relative_to(TASK)}")

# done.
