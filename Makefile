ORBIDOCS ?= ../orbidocs
PYTHON ?= python3
VENV := tmp/faq-venv

# A combined build and check must observe the newly written files even with -j.
.NOTPARALLEL:
.PHONY: faq check-faq

faq: $(VENV)/.ready
	$(VENV)/bin/python scripts/build-emergat-faq.py "$(ORBIDOCS)"

check-faq: $(VENV)/.ready
	$(VENV)/bin/python scripts/build-emergat-faq.py --check "$(ORBIDOCS)"

$(VENV)/.ready: requirements-faq.txt
	$(PYTHON) -m venv $(VENV)
	$(VENV)/bin/python -m pip install --disable-pip-version-check -r $<
	touch $@
