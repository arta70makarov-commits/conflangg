PYTHON ?= python3
INPUT ?= examples/webserver.cfg

.PHONY: install test run clean

install:
	$(PYTHON) -m pip install -r requirements.txt

test:
	$(PYTHON) -m pytest -q

run:
	PYTHONPATH=src $(PYTHON) -m conf_lang --input $(INPUT)

clean:
	rm -rf .pytest_cache
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
