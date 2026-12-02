# Backlog

| ID | Assignee | Points | Depends on | Description and acceptance criteria | Status and evidence |
| --- | --- | ---: | --- | --- | --- |
| OS-01 | Emil | 4 | — | Repository policies, license, templates, roles, durable development and planning docs | Verified in the repository. Foundation commit `1b69c07` |
| OS-02 | Emil | 5 | OS-01 | PostgreSQL, FastAPI, migrations, DB-aware health, Vite layout, proxy and CI | Implemented. Native PostgreSQL 16 startup, API proxy and Compose config passed. Compose runtime blocked by host storage |
| OS-03 | Emil | 5 | OS-02 | Published-only persisted catalog, metadata, statistics and repeatable labeled demo import | Verified. Migration, API integration tests, real browser data and repeat import passed |
| OS-04 | Emil | 5 | OS-03 | Server-side search, filters, deterministic sorting and pagination, shareable URL state | Verified with PostgreSQL tests, frontend interactions and a real browser |
| OS-05 | Emil | 6 | OS-04 | Details, About, accessibility, tests, real OpenAPI and Phase B handoff | Implemented. Details and provider navigation passed the browser smoke. Tests, audits and OpenAPI verified. See infrastructure and design-check limitations in [verification](VERIFICATION.md) |
| OS-06 | Misha | 5 | OS-05 | Account-free submissions are validated, persisted as pending and kept private | Verified. `42be6ed`, UI in `b2237e0`. PostgreSQL tests cover validation, privacy, honeypot and 429. Browser and Compose smoke passed |
| OS-07 | Misha | 5 | OS-06 | Private CLI review and atomic, duplicate-safe publication, with verification tracked separately | Verified. `fae64bd`. Tests cover concurrent approvals, slug conflicts with full rollback, rejection and separate verification. Recorded CLI session against PostgreSQL |
| OS-08 | Misha | 5 | OS-05 | Deadline API and calendar with separate rolling entries, plus saved identifiers that persist locally | Verified. API `893d6c4`, UI `b2237e0`. Backend window tests, Vitest calendar and storage tests, browser smoke at 320–1280 px |
| OS-09 | Misha | 5 | OS-05 | Public CSV/JSON downloads with attribution, spreadsheet protection and licensing information | Verified. `8750ff5`, Open data page `b2237e0`. Tests cover metadata, formula neutralization and exclusion of private data. Browser download checked |
| OS-10 | Misha | 5 | OS-06–OS-09 | Expand verified data, run full integration and accessibility checks, update evidence and prepare release | Implemented. Seven official programmes in `26e9cf2`, Compose startup verified, docs and evidence updated. Open: maintainer verification of official entries and an independent accessibility review |

The [verification record](VERIFICATION.md) lists executed checks and blockers. See [handoff](HANDOFF.md) for the Phase B design and release follow-ups.
