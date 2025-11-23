.PHONY: setup lfs-pull fmt test ingest-sqlite ingest-duckdb

setup:
	python -m pip install --upgrade pip
	pip install -e .
	pip install pre-commit
	pre-commit install

lfs-pull:
	git lfs pull
	git lfs checkout

fmt:
	ruff . --fix || true
	black .

test:
	python -m pytest -q

ingest-sqlite:
	sc-lab ingest --src datasets/raw --db data/skillcorner.sqlite --engine sqlite

ingest-duckdb:
	sc-lab ingest --src datasets/raw --db data/skillcorner.duckdb --engine duckdb
