# A-Maze-ing - common tasks
#
#   make install   create .venv and install the development tools
#   make run       run the program with the default config.txt
#   make debug     run the program inside pdb
#   make lint      flake8 + mypy (flags required by the subject)
#   make lint-strict  flake8 + mypy --strict
#   make test      run the pytest suite
#   make analyze   check maze.txt with the provided maze_analyzer.py
#   make build     build the mazegen wheel and copy it to the repo root
#   make clean     remove caches and build artefacts

PYTHON ?= python3
VENV    = .venv
BIN     = $(VENV)/bin
CONFIG ?= config.txt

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
	$(BIN)/flake8 .
	$(BIN)/mypy . $(MYPY_FLAGS)

lint-strict:
	$(BIN)/flake8 .
	$(BIN)/mypy . --strict

test:
	$(BIN)/pytest -q

analyze:
	$(PYTHON) maze_analyzer.py maze.txt --max-dead-ends 0

build:
	rm -rf build dist mazegen.egg-info
	$(BIN)/python -m build --wheel --sdist
	cp dist/mazegen-*.whl .
	@echo "Wheel copied to the repository root:" && ls mazegen-*.whl

clean:
	rm -rf build dist mazegen.egg-info .mypy_cache .pytest_cache
	find . -name "__pycache__" -type d -prune -exec rm -rf {} +
	find . -name "*.pyc" -delete
