#
# Author: SW
# Maintainer(s): SW
# License: MIT License, Sierra Wells 2026
# ---------------------------------------------

# Clean: distance to Mexico's borders
#
# Input: `input/6_import_border_distance.csv` (symlink to `import/output/`),
# `output/2_clean_census.csv` (list of 2020 municipalities)
# Output: `output/6_clean_border_distance.csv`

# ---- Imports ----

from pathlib import Path

import pandas as pd

# ---- Read data ----

TASK = Path(__file__).resolve().parents[1]  # this script is in <task>/src/

distances = pd.read_csv(TASK / "input" / "6_import_border_distance.csv", dtype={"cvegeo": str})
census = pd.read_csv(TASK / "output" / "2_clean_census.csv", dtype={"cvegeo": str})

# ---- Constants ----

DISTANCE_COLUMNS = ["dist_us_border_km", "dist_south_border_km"]
# Municipalities on each border, as a check (Tijuana, Juárez, Nuevo Laredo;
# Suchiate, Othón P. Blanco). Natural Earth's simplified borders can be a few km off.
ON_US_BORDER = ["02004", "08037", "28027"]
ON_SOUTH_BORDER = ["07087", "23004"]
NEAR_BORDER_KM = 5
OUTPUT_FILE = TASK / "output" / "6_clean_border_distance.csv"

# ---- Check the distances ----

border_distance = distances[["cvegeo"] + DISTANCE_COLUMNS]

assert set(border_distance["cvegeo"]) == set(census["cvegeo"]) and border_distance["cvegeo"].is_unique
assert (border_distance[DISTANCE_COLUMNS] >= 0).all().all()
on_border = border_distance.set_index("cvegeo")
assert (on_border.loc[ON_US_BORDER, "dist_us_border_km"] < NEAR_BORDER_KM).all()
assert (on_border.loc[ON_SOUTH_BORDER, "dist_south_border_km"] < NEAR_BORDER_KM).all()

print(border_distance[DISTANCE_COLUMNS].describe().round(1))

# ---- Write output ----

border_distance.to_csv(OUTPUT_FILE, index=False)
print(f"Wrote {len(border_distance):,} rows to {OUTPUT_FILE.relative_to(TASK)}")

# done.
