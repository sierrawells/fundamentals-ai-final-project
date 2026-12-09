#
# Authors:     SW
# Maintainers: SW
# Copyright:   2026, Sierra Wells, MIT License
# ===============================================
# Task: import
# Targets are listed from the last step to the first.
# Each target depends on its script (first, so $< runs it), the hand/ files
# it reads, and the input/ files (or earlier outputs) it reads. The raw zips
# are represented by output/0_download_raw.txt, which lists their hashes.

PYTHON ?= python3

.PHONY: all \
	clean

all: output/7_import_boundaries.gpkg \
	output/6_import_border_distance.csv \
	output/5_import_neighbors.csv \
	output/4_import_urban_area_municipalities.csv \
	output/4_import_urban_area_localities.csv \
	output/3_import_homicides.csv \
	output/2_import_census.csv \
	output/1_import_fosas.csv

clean:
	rm -rf output/*

output/7_import_boundaries.gpkg: src/7_import_boundaries.py \
	hand/mg2020.yaml \
	output/0_download_raw.txt
	$(PYTHON) $<

output/6_import_border_distance.csv: src/6_import_border_distance.py \
	hand/mg2020.yaml \
	hand/borders.yaml \
	output/0_download_raw.txt
	$(PYTHON) $<

output/5_import_neighbors.csv: src/5_import_neighbors.py \
	hand/mg2020.yaml \
	output/0_download_raw.txt
	$(PYTHON) $<

# Script 4 writes both files: the localities file is made with the
# municipalities file
output/4_import_urban_area_localities.csv: output/4_import_urban_area_municipalities.csv

output/4_import_urban_area_municipalities.csv: src/4_import_urban_area.py \
	hand/mg2020.yaml \
	output/0_download_raw.txt
	$(PYTHON) $<

output/3_import_homicides.csv: src/3_import_homicides.py \
	hand/edr.yaml \
	output/0_download_raw.txt
	$(PYTHON) $<

output/2_import_census.csv: src/2_import_census.py \
	hand/census.yaml \
	output/0_download_raw.txt
	$(PYTHON) $<

output/1_import_fosas.csv: src/1_import_fosas.py \
	hand/pcdf.yaml \
	output/0_download_raw.txt
	$(PYTHON) $<

# Downloads the raw zips into input/ (about 650 MB) and checks their hashes
output/0_download_raw.txt: src/0_download_raw.py \
	hand/pcdf.yaml \
	hand/census.yaml \
	hand/edr.yaml \
	hand/mg2020.yaml \
	hand/borders.yaml
	$(PYTHON) $<

# done.
