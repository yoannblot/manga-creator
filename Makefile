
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
	$(DOCKER_RUN) ruff check src/
	$(DOCKER_RUN) ruff check tests/

format:
	$(DOCKER_RUN) ruff format src/
	$(DOCKER_RUN) ruff format tests/

type-check:
	$(DOCKER_RUN) pyright --project pyrightconfig.json src/
	$(DOCKER_RUN) pyright --project tests/pyrightconfig.json tests/

quality: format type-check test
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
