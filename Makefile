.PHONY: setup test lint fmt run report compare power dashboard clean

PY ?= python3
VENV ?= .venv
BIN := $(VENV)/bin

setup:
	$(PY) -m venv $(VENV)
	$(BIN)/pip install --upgrade pip
	$(BIN)/pip install -e ".[dev]"
	$(BIN)/pre-commit install || true

test:
	$(BIN)/pytest tests/ -q

lint:
	$(BIN)/ruff check src tests

fmt:
	$(BIN)/ruff check --fix src tests
	$(BIN)/ruff format src tests

run:
	$(BIN)/dpm run

report:
	$(BIN)/dpm report

compare:
	$(BIN)/dpm compare

power:
	$(BIN)/dpm power

dashboard:
	$(BIN)/streamlit run dashboard/app.py

clean:
	rm -rf results/ data/raw_data.csv .pytest_cache .ruff_cache
