#
# Author: SW
# Maintainer(s): SW
# License: MIT License, Sierra Wells 2026
# ---------------------------------------------

# Import: download the raw data
#
# Input: hand/pcdf.yaml, hand/census.yaml, hand/edr.yaml, hand/mg2020.yaml,
# hand/borders.yaml (url, file name and sha256 of each raw file)
# Output: the raw zips in input/ (about 650 MB), and
# output/0_download_raw.txt, the list of files and their sha256 hashes

# Notes
# - Files already in input/ with the right hash are not downloaded again.
# - If a source replaces a file, its hash changes and this script stops:
#   update the hash in hand/ only after checking the new file.

# ---- Imports ----

import hashlib
import urllib.request
from pathlib import Path

import yaml

# ---- Read data ----

TASK = Path(__file__).resolve().parents[1]  # this script is in <task>/src/


def read_yaml(name):
    with open(TASK / "hand" / name) as f:
        return yaml.safe_load(f)


# ---- Constants ----

SINGLE_FILE_SOURCES = ["pcdf.yaml", "census.yaml", "mg2020.yaml", "borders.yaml"]
EDR_CONFIG = read_yaml("edr.yaml")  # one zip per year, in input/edr/
OUTPUT_FILE = TASK / "output" / "0_download_raw.txt"
CHUNK_BYTES = 1024 * 1024

# ---- Functions ----

def raw_files():
    """(path in input/, url, sha256) for every raw file listed in hand/."""
    files = []
    for name in SINGLE_FILE_SOURCES:
        config = read_yaml(name)
        files.append((TASK / "input" / config["zip_file"], config["url"], config["sha256"]))
    for file_info in EDR_CONFIG["files"].values():
        path = TASK / "input" / EDR_CONFIG["folder"] / file_info["zip_file"]
        files.append((path, file_info["url"], file_info["sha256"]))
    return files


def sha256(path):
    """sha256 of a file, read in chunks so large zips don't fill memory."""
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(CHUNK_BYTES), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download(url, path):
    """Download url to path, through a temporary file so a failed download leaves nothing."""
    path.parent.mkdir(parents=True, exist_ok=True)
    partial = path.with_name(path.name + ".part")
    # Some servers refuse Python's default user agent
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request) as response, open(partial, "wb") as f:
        while chunk := response.read(CHUNK_BYTES):
            f.write(chunk)
    partial.rename(path)


# ---- Download and check every file ----

lines = []
for path, url, expected in raw_files():
    if path.exists() and sha256(path) == expected:
        print(f"already here: {path.relative_to(TASK)}")
    else:
        print(f"downloading:  {path.relative_to(TASK)}", flush=True)
        download(url, path)
    actual = sha256(path)
    assert actual == expected, (
        f"{path.name} has a different sha256 than the one in hand/; "
        "the source may have replaced it")
    lines.append(f"{actual}  {path.relative_to(TASK)}")

# ---- Write output ----

OUTPUT_FILE.write_text("\n".join(lines) + "\n")
print(f"Wrote {len(lines)} hashes to {OUTPUT_FILE.relative_to(TASK)}")

# done.
