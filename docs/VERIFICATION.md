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


# Phase B verification

Local checks ran on 2026-12-02 on Linux, using Python 3.12.12, Node 24.23.0 and PostgreSQL 16 (official `postgres:16` image in Podman). Integration tests used a dedicated `openscholar_test` database. The browser smoke used a separate `openscholar_demo` database.

| Check | Observed result |
| --- | --- |
| Backend Ruff lint and format | Passed |
| Alembic | `20261202_02` upgrades, and `alembic check` reports no drift. The round-trip test downgrades to base and upgrades again |
| Backend pytest | 43 passed (25 Phase A, 18 new). New tests cover submission validation and privacy, the honeypot, 429, concurrent and repeated approval, slug conflicts with rollback, rejection, verification, the deadline window, export metadata, CSV formula neutralization and the official dataset |
| Frontend lint, TypeScript, build | Passed |
| Frontend Vitest | 19 passed across 7 files (9 new): saved storage and page, calendar helpers and page, suggestion form (success, field errors, 429), Open data and navigation |
| OpenAPI | Regenerated from the live app. Frontend types regenerated with `npm run generate:api` |
| Native full stack | FastAPI and Vite against PostgreSQL. Submission (202), deadlines, CSV headers and download, saves, calendar navigation and the Suggest form checked in Chromium through Playwright. No console errors. No horizontal overflow at 320, 390, 768 and 1280 px on all new routes |
| Moderation CLI | `list`, `show`, `approve` and a refused second `approve` (exit code 1) ran against the demo database. See [screenshot](screenshots/phase-b-moderation-cli.png) |
| Compose startup | Verified with Podman and Docker Compose 2.40.3. Steps: `build`, `up --wait postgres`, `run backend alembic upgrade head`, `up --wait`, both imports (24 and 8 inserted). Through Nginx on the frontend port: `/health` ok, SPA route 200, stats, submission 202, CSV 200. The 11th submission in the window returned 429 with `Retry-After`, which confirms the `X-Real-IP` key. `compose down` reported a rootless-network warning from Podman, and the leftover container and volume were removed by hand |
| Dependencies | `pip-audit` found no known vulnerabilities in either Python lock. `npm audit --audit-level=low` found 0 |
| Dataset | The seven new official entries validate as `OpportunityInput`. Their pages were read on 2026-12-02. Bolashak, MEXT and the Swedish Institute were left out because their official pages did not load. All entries remain unverified pending a maintainer check |

Not done: an independent accessibility audit with assistive technology, human code review (requested through the pull request), and a GitHub Actions run, which starts when the branch is pushed.
