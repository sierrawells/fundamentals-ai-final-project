#
# Authors:     SW
# Maintainers: SW
# Copyright:   2026, Sierra Wells, MIT License
# ===============================================
# Task: write
# Knits the article (IEEE conference format) from the model outputs in
# input/ (symlinks to model/output/). Needs R with rmarkdown, rticles,
# knitr, dplyr, tidyr and jsonlite, and a LaTeX distribution (e.g. TinyTeX).

INPUTS := $(wildcard input/*)

.PHONY: all \
	clean

all: output/1_fosas_report.pdf

output/1_fosas_report.pdf: src/1_fosas_report.Rmd src/IEEEtran.cls $(INPUTS)
	Rscript -e 'rmarkdown::render("$<", output_dir = "output", quiet = TRUE)'

clean:
	find output -type f -delete

# done.
