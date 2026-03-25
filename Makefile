.PHONY: up down seed test

up:
	docker-compose up --build -d

down:
	docker-compose down

seed:
	python scripts/seed.py

test:
	pip install -e ".[dev]"
	coverage run -m pytest
	coverage report -m
