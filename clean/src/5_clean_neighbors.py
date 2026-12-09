#
# Author: SW
# Maintainer(s): SW
# License: MIT License, Sierra Wells 2026
# ---------------------------------------------

# Clean: neighboring municipalities
#
# Input: `input/5_import_neighbors.csv` (symlink to `import/output/`),
# `output/2_clean_census.csv` (list of 2020 municipalities)
# Output: `output/5_clean_neighbors.csv`

# ---- Imports ----

from pathlib import Path

import pandas as pd

# ---- Read data ----

TASK = Path(__file__).resolve().parents[1]  # this script is in <task>/src/

neighbors = pd.read_csv(TASK / "input" / "5_import_neighbors.csv",
                        dtype={"cvegeo": str, "neighbor_cvegeo": str})
census = pd.read_csv(TASK / "output" / "2_clean_census.csv", dtype={"cvegeo": str})

# ---- Constants ----

OUTPUT_FILE = TASK / "output" / "5_clean_neighbors.csv"

# ---- Check the neighbor list ----

municipalities = set(census["cvegeo"])
pairs = set(zip(neighbors["cvegeo"], neighbors["neighbor_cvegeo"]))

assert set(neighbors["cvegeo"]) | set(neighbors["neighbor_cvegeo"]) <= municipalities
assert {(b, a) for a, b in pairs} == pairs, "Some pairs appear in only one direction"
assert not neighbors.duplicated().any()
without = municipalities - set(neighbors["cvegeo"])
assert not without, f"Municipalities with no neighbors: {sorted(without)}"

per_municipality = neighbors.groupby("cvegeo").size()
print(f"{len(pairs) // 2:,} pairs; neighbors per municipality:")
print(per_municipality.describe())

# ---- Write output ----

neighbors.to_csv(OUTPUT_FILE, index=False)
print(f"Wrote {len(neighbors):,} rows to {OUTPUT_FILE.relative_to(TASK)}")

# done.
