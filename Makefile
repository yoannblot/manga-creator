.PHONY: up down test clean shell build

up:
	docker-compose up -d

down: clean
	docker-compose down --remove-orphans

test:
	docker-compose run app pytest tests/ -v

clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

shell:
	docker-compose run --rm app /bin/bash

build:
	docker-compose build
