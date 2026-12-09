#
# Author: SW
# Maintainer(s): SW
# License: MIT License, Sierra Wells 2026
# ---------------------------------------------

# Import: neighboring municipalities (queen contiguity)
#
# Input: `input/mg_2020_integrado.zip`, `hand/mg2020.yaml`
# Output: `output/5_import_neighbors.csv`, one row per pair of neighbors
# (each pair appears twice, once in each direction)

# ---- Imports ----

import hashlib
from pathlib import Path

import geopandas as gpd
import pandas as pd
import yaml

# ---- Read data ----

TASK = Path(__file__).resolve().parents[1]  # this script is in <task>/src/

with open(TASK / "hand" / "mg2020.yaml") as f:
    mg_config = yaml.safe_load(f)

ZIP_PATH = TASK / "input" / mg_config["zip_file"]
zip_hash = hashlib.sha256(ZIP_PATH.read_bytes()).hexdigest()
assert zip_hash == mg_config["sha256"], "The zip differs from the one in hand/mg2020.yaml"

municipalities = gpd.read_file(f"/vsizip/{ZIP_PATH}/{mg_config['municipalities_layer']}")
print(f"{len(municipalities):,} municipalities; projection in meters: {municipalities.crs.axis_info[0].unit_name}")

# ---- Constants ----

TOLERANCE_M = mg_config["contiguity_tolerance_m"]
OUTPUT_FILE = TASK / "output" / "5_import_neighbors.csv"

# ---- Functions ----

def queen_neighbors(polygons, tolerance):
    """Pairs of municipalities whose polygons touch, within a tolerance in meters."""
    widened = polygons[["CVEGEO", "geometry"]].copy()
    widened["geometry"] = widened.buffer(tolerance)
    # sjoin finds every pair of widened polygons that intersect
    pairs = gpd.sjoin(widened, widened, predicate="intersects")
    pairs = pairs.rename(columns={"CVEGEO_left": "cvegeo", "CVEGEO_right": "neighbor_cvegeo"})
    pairs = pairs[pairs["cvegeo"] != pairs["neighbor_cvegeo"]]  # not itself
    return pairs[["cvegeo", "neighbor_cvegeo"]].sort_values(["cvegeo", "neighbor_cvegeo"])

# ---- Find neighbors ----

neighbors = queen_neighbors(municipalities, TOLERANCE_M).reset_index(drop=True)

# Every pair appears in both directions
reverse = set(zip(neighbors["neighbor_cvegeo"], neighbors["cvegeo"]))
assert reverse == set(zip(neighbors["cvegeo"], neighbors["neighbor_cvegeo"]))

per_municipality = neighbors.groupby("cvegeo").size()
no_neighbors = sorted(set(municipalities["CVEGEO"]) - set(per_municipality.index))
print(f"{len(neighbors) // 2:,} pairs of neighbors")
print(f"Neighbors per municipality: median {per_municipality.median():.0f}, "
      f"min {per_municipality.min()}, max {per_municipality.max()}")
print("Municipalities with no neighbors:",
      municipalities.loc[municipalities["CVEGEO"].isin(no_neighbors), ["CVEGEO", "NOMGEO"]].values.tolist())

# ---- Write output ----

neighbors.to_csv(OUTPUT_FILE, index=False)
print(f"Wrote {len(neighbors):,} rows to {OUTPUT_FILE.relative_to(TASK)}")

# done.
