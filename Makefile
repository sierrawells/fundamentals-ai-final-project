#
# Authors:     SW
# Maintainers: SW
# Copyright:   2026, Sierra Wells, MIT License
# ===============================================
# make           installs the packages in a virtual environment (.venv/)
#                and runs the model notebook, using the clean data already
#                in the repository. No API key or raw data needed.
# make data      reruns the import and clean scripts affected by a change
#                (script, hand/ file or input), then runs the model.
# make rebuild   deletes the import/ and clean/ outputs, downloads the raw
#                data (about 650 MB) and rebuilds everything (a few minutes,
#                plus the download). Use this right after a git clone.
# make clean_output  deletes every generated file (keeps the agents' saved
#                answers in model/output/).
# make write     knits the article from the model outputs (needs R and LaTeX,
#                so it is not part of make).

VENV := .venv
PYTHON := $(CURDIR)/$(VENV)/bin/python
# Made once the packages are installed
INSTALLED := $(VENV)/installed.stamp

.PHONY: all \
	data \
	rebuild \
	clean_output \
	import \
	clean \
	model \
	write

all: model

data: clean
	$(MAKE) model

rebuild: clean_output
	$(MAKE) data

# Delete every generated file so the whole pipeline rebuilds from scratch
clean_output:
	-cd import && $(MAKE) clean
	-cd clean && $(MAKE) clean
	-cd model && $(MAKE) clean
	-cd write && $(MAKE) clean

# The model reads the clean outputs already in the repository, so by default
# it does not depend on the import and clean tasks (make data runs them first)
# The article reads the model outputs already in the repository
write:
	cd $@ && $(MAKE)

model: $(INSTALLED)
	cd $@ && $(MAKE) PYTHON=$(PYTHON)

clean: $(INSTALLED) import
	cd $@ && $(MAKE) PYTHON=$(PYTHON)

import: $(INSTALLED)
	cd $@ && $(MAKE) PYTHON=$(PYTHON)

# Virtual environment with the packages in requirements.txt (Python 3.12+)
$(INSTALLED): requirements.txt
	python3 -m venv $(VENV)
	$(PYTHON) -m pip install --upgrade pip
	$(PYTHON) -m pip install -r requirements.txt
	touch $@

# done.
