
DOCKER_RUN := docker compose run --rm app

up:
	docker compose up -d

down: clean
	docker compose down --remove-orphans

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

format-check:
	$(DOCKER_RUN) ruff format --check src/ --config quality-tools/ruff/src.toml
	$(DOCKER_RUN) ruff format --check tests/ --config quality-tools/ruff/tests.toml

type-check:
	$(DOCKER_RUN) pyright --project quality-tools/pyright/src.json src/
	$(DOCKER_RUN) pyright --project quality-tools/pyright/unit-tests.json tests/unit/
	$(DOCKER_RUN) pyright --project quality-tools/pyright/integration-tests.json tests/integration/

dead-code:
	$(DOCKER_RUN) vulture --config quality-tools/vulture/pyproject.toml

layer-check:
	$(DOCKER_RUN) lint-imports quality-tools/import-linter/pyproject.toml --cache-dir /tmp/import-linter

mutation:
	$(DOCKER_RUN) quality-tools/mutmut/run.sh

# Read-only checks, safe to run in parallel: make -j4 check
check: lint format-check dead-code type-check layer-check test mutation

quality: format fix
	$(MAKE) -j4 check
	@echo "✓ All quality checks passed!"

clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	$(DOCKER_RUN) find . -type d -name __pycache__ -exec rm -rf {} +
	$(DOCKER_RUN) find . -type f -name "*.pyc" -delete
	docker compose down --remove-orphans

# make import SOURCE=~/scans/op-106 TITLE="One Piece" VOLUME=106 [OUTPUT=~/Mangas]
# SOURCE is a directory or a CBZ archive; OUTPUT defaults to the directory containing it.
# Both are mounted under their own path, so that messages show paths valid on the host.
import: export IMPORT_SOURCE = $(subst ~/,$(HOME)/,$(SOURCE))
import: export IMPORT_OUTPUT = $(subst ~/,$(HOME)/,$(OUTPUT))
import: export IMPORT_TITLE = $(TITLE)
import: export IMPORT_VOLUME = $(VOLUME)
import:
	$(if $(and $(SOURCE),$(TITLE),$(VOLUME)),,$(error Usage: make import SOURCE=<directory or cbz> TITLE=<series> VOLUME=<number> [OUTPUT=<directory>]))
	@source=$$(realpath "$$IMPORT_SOURCE") && \
	output=$${IMPORT_OUTPUT:-$$(dirname "$$source")} && \
	mkdir -p "$$output" && output=$$(realpath "$$output") && \
	docker compose run --rm -v "$$output:$$output" -v "$$source:$$source:ro" app \
		python console.py import-volume "$$IMPORT_TITLE" "$$IMPORT_VOLUME" "$$source" "$$output"

shell:
	$(DOCKER_RUN) /bin/bash

build:
	docker compose build

install:
	uv pip install -e ".[dev]"

update:
	uv lock --upgrade
	@echo "✓ Dependencies updated! Run: make build && make quality"
