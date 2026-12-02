# Phase A verification

Local checks ran on 2026-12-02 using Python 3.12.6, Node 24.14.1 and PostgreSQL 16.15. The PostgreSQL integration suite used a dedicated `openscholar_test` database. The browser used a separate `openscholar_demo` database.

| Check | Observed result |
| --- | --- |
| Backend Ruff lint and format | Passed. 32 Python files formatted |
| Alembic and database constraints | Upgraded on PostgreSQL 16, passed `alembic check`, and tested downgrade/upgrade and constraints |
| Backend pytest | 25 passed, including 5 PostgreSQL integration tests |
| Fixture import | Inserted 24 demo entries and 1 optional official-source entry. Repeat demo import inserted 0 and skipped 24 |
| Frontend lock installation | `npm ci` installed the locked tree in a clean directory |
| Frontend lint and TypeScript | Passed ESLint and `tsc --noEmit` |
| Frontend Vitest | 10 passed across 3 test files |
| Frontend production build | Vite build passed |
| OpenAPI | Export from current FastAPI matches the checked-in schema. The live schema and Swagger responded with HTTP 200 |
| Native full-stack startup | FastAPI and Vite started independently. `/health` returned `{"status":"ok","database":"ok"}`. Vite proxied API requests to the PostgreSQL-backed application |
| Browser smoke | Real catalog load, filtering, sort, search, pagination, URL reload, keyboard skip and focus, UTC deadline bounds, expired records, details, filtered return navigation, Oxford application link, About and both 404 states passed. Checked catalog overflow at 1440, 1024, 768, 390 and 320 px. [Four screenshots](screenshots/README.md) |
| Compose configuration | `docker compose config --quiet` passed |
| Compose startup | Blocked. The PostgreSQL image pull stalled, and the Windows system drive reported zero free bytes. The container images and Nginx runtime were not verified |
| Dependencies | `pip-audit` reported no known vulnerabilities for both pinned Python locks. `npm audit --audit-level=low` reported zero |
| Design-taste checker | The extra checker timed out. The independent Playwright smoke and screenshot review completed |
| GitHub Actions | Workflow files are configured. The work stayed local, so no remote run was inspected |

The native PostgreSQL 16 test instance used the checksum-verified [Zonky test binary package](https://github.com/zonkyio/embedded-postgres-binaries). This was only a test-environment choice. The repository targets the official PostgreSQL image in Compose and CI.
