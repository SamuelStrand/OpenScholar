# Backlog

| ID | Assignee | Points | Depends on | Description and acceptance criteria | Status and evidence |
| --- | --- | ---: | --- | --- | --- |
| OS-01 | Emil | 4 | — | Repository policies, license, templates, roles, durable development and planning docs | Verified in the repository. Foundation commit `1b69c07` |
| OS-02 | Emil | 5 | OS-01 | PostgreSQL, FastAPI, migrations, DB-aware health, Vite layout, proxy and CI | Implemented. Native PostgreSQL 16 startup, API proxy and Compose config passed. Compose runtime blocked by host storage |
| OS-03 | Emil | 5 | OS-02 | Published-only persisted catalog, metadata, statistics and repeatable labeled demo import | Verified. Migration, API integration tests, real browser data and repeat import passed |
| OS-04 | Emil | 5 | OS-03 | Server-side search, filters, deterministic sorting and pagination, shareable URL state | Verified with PostgreSQL tests, frontend interactions and a real browser |
| OS-05 | Emil | 6 | OS-04 | Details, About, accessibility, tests, real OpenAPI and Phase B handoff | Implemented. Details and provider navigation passed the browser smoke. Tests, audits and OpenAPI verified. See infrastructure and design-check limitations in [verification](VERIFICATION.md) |
| OS-06 | Misha | 5 | OS-05 | Account-free submissions are validated, persisted as pending and kept private | Planned |
| OS-07 | Misha | 5 | OS-06 | Private CLI review and atomic, duplicate-safe publication, with verification tracked separately | Planned |
| OS-08 | Misha | 5 | OS-05 | Deadline API and calendar with separate rolling entries, plus saved identifiers that persist locally | Planned |
| OS-09 | Misha | 5 | OS-05 | Public CSV/JSON downloads with attribution, spreadsheet protection and licensing information | Planned |
| OS-10 | Misha | 5 | OS-06–OS-09 | Expand verified data, run full integration and accessibility checks, update evidence and prepare release | Planned |

The [verification record](VERIFICATION.md) lists executed checks and blockers. See [handoff](HANDOFF.md) for Phase B integration requirements.
