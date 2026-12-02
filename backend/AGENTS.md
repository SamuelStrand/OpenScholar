# Backend instructions

Follow root AGENTS.md. Organize business code in `app/apps/<domain>` with thin routers, services for use cases and transaction coordination, and repositories for SQL. Keep application errors independent of HTTP and map them centrally. Inject request-scoped async sessions and services. Repositories may flush. The outer use case commits or rolls back; cross-module calls share that session.

Use SQLAlchemy 2 typed mappings and a single metadata registry. Use UUIDs, UTC-aware timestamps, constraints, bound queries and Alembic migrations. Import implemented models in Alembic and verify upgrades on isolated PostgreSQL. Keep Pydantic request and public response schemas explicit. Only the Opportunities service is a cross-domain interface for public catalog operations.

From `backend/`, run `ruff check .`, `ruff format --check .` and `pytest`. Supply `TEST_DATABASE_URL` for PostgreSQL tests and use a disposable database whose name ends in `_test`. Never run integration tests against development or production or replace PostgreSQL with SQLite.
