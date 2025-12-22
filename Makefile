
DOCKER_RUN := docker-compose run --rm app

up:
	docker-compose up -d

down: clean
	docker-compose down --remove-orphans

test:
	$(DOCKER_RUN) pytest tests/ -v --randomly-seed=12345

test-coverage:
	$(DOCKER_RUN) pytest tests/ -v --cov=src --cov-report=term-missing

lint:
	$(DOCKER_RUN) ruff check src/ --config quality-tools/ruff/src.toml
	$(DOCKER_RUN) ruff check tests/ --config quality-tools/ruff/tests.toml
	$(DOCKER_RUN) pylint --rcfile=quality-tools/pylint/.pylintrc src/manga_creator/application/

fix:
	$(DOCKER_RUN) ruff check --fix src/ --config quality-tools/ruff/src.toml
	$(DOCKER_RUN) ruff check --fix tests/ --config quality-tools/ruff/tests.toml

format:
	$(DOCKER_RUN) ruff format src/ --config quality-tools/ruff/src.toml
	$(DOCKER_RUN) ruff format tests/ --config quality-tools/ruff/tests.toml

type-check:
	$(DOCKER_RUN) pyright --project quality-tools/pyright/src.json src/
	$(DOCKER_RUN) pyright --project quality-tools/pyright/unit-tests.json tests/unit/
	$(DOCKER_RUN) pyright --project quality-tools/pyright/integration-tests.json tests/integration/

dead-code:
	$(DOCKER_RUN) vulture src/ console.py config_di.py

layer-check:
	$(DOCKER_RUN) bash -c "cd /app && PYTHONPATH=/app/src lint-imports --config quality-tools/import-linter/pyproject.toml --cache-dir /tmp/import-linter"

quality: format fix dead-code type-check layer-check test
	@echo "✓ All quality checks passed!"

clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	$(DOCKER_RUN) find . -type d -name __pycache__ -exec rm -rf {} +
	$(DOCKER_RUN) find . -type f -name "*.pyc" -delete
	docker-compose down --remove-orphans

shell:
	$(DOCKER_RUN) /bin/bash

build:
	docker-compose build

install:
	uv pip install -e ".[dev]"

update:
	uv lock --upgrade
	@echo "✓ Dependencies updated! Run: make build && make quality"
