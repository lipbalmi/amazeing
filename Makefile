PYTHON ?= python3
VENV    = .venv
BIN     = $(VENV)/bin
CONFIG ?= config.txt

SRC     = a_maze_ing.py config.py display.py output.py maze_analyzer.py mazegen tests

MYPY_FLAGS = --warn-return-any --warn-unused-ignores --ignore-missing-imports \
             --disallow-untyped-defs --check-untyped-defs

.PHONY: install run debug lint lint-strict test analyze build clean

install:
	$(PYTHON) -m venv $(VENV)
	$(BIN)/pip install --upgrade pip
	$(BIN)/pip install -r requirements-dev.txt

run:
	$(PYTHON) a_maze_ing.py $(CONFIG)

debug:
	$(PYTHON) -m pdb a_maze_ing.py $(CONFIG)

lint:
	$(BIN)/flake8 $(SRC)
	$(BIN)/mypy $(SRC) $(MYPY_FLAGS)

lint-strict:
	$(BIN)/flake8 $(SRC)
	$(BIN)/mypy $(SRC) --strict

test:
	$(BIN)/pytest -q

analyze:
	$(PYTHON) maze_analyzer.py maze.txt --max-dead-ends 0

build:
	rm -rf build dist mazegen.egg-info
	$(BIN)/python -m build --wheel --sdist
	cp dist/mazegen-*.whl .

clean:
	rm -rf build dist mazegen.egg-info .mypy_cache .pytest_cache
	find . -name "__pycache__" -type d -prune -exec rm -rf {} +
	find . -name "*.pyc" -delete
