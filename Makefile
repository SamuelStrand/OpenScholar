.PHONY: up down migrate seed config

up:
	docker compose up --build -d

down:
	docker compose down

migrate:
	docker compose exec backend alembic upgrade head

seed:
	docker compose exec backend python -m app.cli import-opportunities /data/examples/opportunities.json

config:
	docker compose config --quiet
