.PHONY: help setup data test lint fmt up down clean week

help:
	@echo "setup   Create venv and install dependencies"
	@echo "data    Generate the synthetic dental dataset into data/raw"
	@echo "test    Run the full test suite"
	@echo "week    Run one week's tests, e.g. make week W=01"
	@echo "lint    Ruff check"
	@echo "fmt     Ruff format + autofix"
	@echo "up      Start Postgres, Kafka, MinIO, MLflow via docker compose"
	@echo "down    Stop the stack"
	@echo "clean   Remove generated data and caches"

setup:
	python3 -m venv .venv
	./.venv/bin/pip install --upgrade pip
	./.venv/bin/pip install -r requirements.txt
	./.venv/bin/pip install -e .
	@echo "Now run:  source .venv/bin/activate"

data:
	python -m dentalpipe.generate --out data/raw --patients 5000 --seed 42

test:
	pytest

week:
	pytest weeks/week$(W)_* -v

lint:
	ruff check .

fmt:
	ruff format .
	ruff check --fix .

up:
	docker compose up -d
	@echo "Postgres  localhost:5432  (dental/dental/dental)"
	@echo "Kafka     localhost:9092"
	@echo "MinIO     http://localhost:9001  (minioadmin/minioadmin)"
	@echo "MLflow    http://localhost:5000"

down:
	docker compose down

clean:
	rm -rf data/raw data/lakehouse .pytest_cache mlruns spark-warehouse metastore_db derby.log
	find . -name __pycache__ -type d -exec rm -rf {} +
