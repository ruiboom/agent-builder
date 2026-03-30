.PHONY: install migrate dev-api dev-ui test test-cov lint typecheck format check

install:
	uv sync

migrate:
	uv run alembic upgrade head

dev-api:
	uv run uvicorn scripts.api.main:create_app --factory --reload --port 8000 --env-file .env

dev-ui:
	cd scripts/ui && npm run dev

test:
	uv run pytest

test-cov:
	uv run pytest --cov --cov-report=term-missing

lint:
	uv run ruff check scripts/ tests/

typecheck:
	uv run mypy scripts/ tests/

format:
	uv run black scripts/ tests/

check: lint typecheck test
