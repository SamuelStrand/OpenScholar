# OpenScholar

Educational opportunities should be accessible to everyone.

OpenScholar brings scholarships, grants, internships, exchanges, fellowships and summer schools into an account-free catalog. Students can compare funding, eligibility and deadlines and follow links to the provider. It is a final project for the Introduction to Open Source course at Kazakh-British Technical University.

Phase A implements the public catalog, keyword search, filters, sorting, pagination and opportunity details. Share a filtered view using its URL. The dataset includes 24 labeled demo listings and one optional Oxford scholarship entry with official source and application links. Phase B adds community submissions, private moderation, deadline calendar, device-local saves and CSV/JSON downloads.

The project aims to support SDG targets 4.3 and 10.2 by reducing information barriers. See the [product scope](docs/PRODUCT.md) and [DPG self-assessment](docs/DPG.md).

## Run with Docker Compose

Requires Docker Engine and Compose v2 or later. The defaults are for local development. Copy `.env.example` to `.env` to customize credentials or ports. Update `DATABASE_URL` if you change the database credentials.

```sh
docker compose build
docker compose up -d --wait postgres
docker compose run --rm backend alembic upgrade head
docker compose up -d --wait
docker compose exec backend python -m app.cli import-opportunities /data/examples/opportunities.json
# Optional official-source example
docker compose exec backend python -m app.cli import-opportunities /data/examples/official-opportunities.json
```

Open the frontend at `http://127.0.0.1:8080`, health at `http://127.0.0.1:8000/health` and Swagger at `http://127.0.0.1:8000/docs`. Repeat the imports safely. Existing slugs are skipped. Stop with `docker compose down`. The database volume persists.

## Run without containers

Use Python 3.12, Node 24 and a local PostgreSQL 16 instance. Create a development database and set `DATABASE_URL` to a `postgresql+asyncpg://user:password@host:port/dbname` URL. In a POSIX shell use `export DATABASE_URL=...`. In PowerShell use `$env:DATABASE_URL = '...'`.

From `backend/`, activate a Python 3.12 virtual environment, then run:

```sh
python -m pip install -r requirements-dev.txt
alembic upgrade head
python -m app.cli import-opportunities ../data/examples/opportunities.json
python -m app.cli import-opportunities ../data/examples/official-opportunities.json
uvicorn app.main:app --port 8000 --no-access-log
```

In a second terminal from `frontend/`, run `npm ci` and `npm run dev`. Open `http://localhost:5173`. Vite proxies requests to port 8000 unless `OPEN_SCHOLAR_PROXY_TARGET` is set.

## Quality checks

- Backend, from `backend/`: `ruff check .`, `ruff format --check .` and `pytest`. Set `TEST_DATABASE_URL` to a dedicated disposable PostgreSQL database ending in `_test`. The suite upgrades it with Alembic and resets its catalog between tests. With no test URL, PostgreSQL integration tests skip. Use `alembic check` with the migrated database URL to check schema drift.
- Frontend, from `frontend/`: `npm ci`, `npm run lint`, `npm run typecheck`, `npm test` and `npm run build`.
- Infrastructure: `docker compose config --quiet`. Dependency scans run `pip-audit` on the backend locks and `npm audit --audit-level=low` on the frontend lock.

See the [verification record](docs/VERIFICATION.md) for local results and the Compose startup blocker.

## Repository guide

| Path | Contents |
| --- | --- |
| `backend/` | FastAPI modular monolith, Pydantic, async SQLAlchemy and PostgreSQL migrations |
| `frontend/` | React, TypeScript, Vite, Tailwind/shadcn-style primitives, Router and TanStack Query |
| `data/` | Example metadata, provenance and licensing |
| `docs/` | [Architecture](docs/ARCHITECTURE.md), [API](docs/API.md), [design](docs/DESIGN.md), [demo](docs/DEMO.md), [screenshots](docs/screenshots/README.md) and [Phase B handoff](docs/HANDOFF.md) |

Emil Kalimullin owns the foundation and catalog. Misha owns community and open-data features. See [team evidence](docs/TEAM.md), the [backlog](docs/BACKLOG.md) and [contribution guide](CONTRIBUTING.md). Application code uses the [MIT license](LICENSE). Original metadata covered by the [data license](data/LICENSE) uses CC0.
