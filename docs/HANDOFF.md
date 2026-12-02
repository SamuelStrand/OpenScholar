# Handoff

## Phase B status (2026-12-02)

OS-06 to OS-10 are implemented on `feat/phase-b`. See the [backlog](BACKLOG.md) for commits and evidence, the [API reference](API.md) for the new endpoints and operator CLI, and [verification](VERIFICATION.md) for results. The Phase B notes below still describe the design that was followed.

Release follow-ups:

- Run `python -m app.cli verify-opportunity <slug>` for each official entry after comparing it with its source.
- Do an accessibility review with a screen reader and keyboard on the new pages.
- For more than one API worker, replace the in-memory submission limit with a shared store ([ADR-008](architecture/decisions/008-in-memory-submission-limit.md)).
- Decide how long rejected suggestions and submitter emails are kept, and record it in the privacy policy.

# Phase A handoff (original)

Phase A delivers the public catalog from database to browser. The dataset is small and its official-source example has no maintainer verification yet. The health probe checks database connectivity. Apply migrations before using the catalog. Review [backlog](BACKLOG.md) for acceptance and verification status and [team](TEAM.md) for local Phase A implementation commits. Run `git log --oneline` to include the final handoff commit. Phase B begins with OS-06 and includes no prerequisite redesign. The root and nested AGENTS.md files are the persistent development instructions.

## Run and verify

[README](../README.md) covers Docker Compose and Windows/POSIX native setup, environment variables, Vite proxy configuration and quality commands. The local Compose frontend uses port 8080 and FastAPI uses port 8000. Set `DATABASE_URL` for development and use an isolated `TEST_DATABASE_URL` whose database name ends in `_test`.

```sh
docker compose build
docker compose up -d --wait postgres
docker compose run --rm backend alembic upgrade head
docker compose up -d --wait
docker compose exec backend python -m app.cli import-opportunities /data/examples/opportunities.json
docker compose exec backend python -m app.cli import-opportunities /data/examples/official-opportunities.json
```

[Verification](VERIFICATION.md) records 25 backend and 10 frontend tests passing, both advisory scans, the production build, and the native PostgreSQL 16 browser smoke. The Compose configuration passed validation. Container startup still needs verification because the image download stalled when the system drive reached zero free bytes. The extra design checker timed out. See [API reference](API.md) for observed JSON, errors, endpoint and filter definitions. The live schema is served at `/openapi.json`. Export it from `backend/` with `python -m app.cli export-openapi ../docs/openapi.json` and regenerate frontend API types with `npm run generate:api`.

## Current code

- `backend/app/apps/opportunities` owns catalog storage, predicates, schemas, service and routing. `Opportunity` stores a UUID, unique slug, summary, eligibility and funding, application and source URLs, an optional deadline, a rolling flag, verification and publication state, demo flag and timestamps. Use the shared database metadata for future models.
- Public routes use only published records. Expired dated records are hidden from default listing, but available by slug or with `include_expired=true`. Rolling and unknown are distinct null-deadline states. Range bounds are UTC-aware and select only fixed deadlines. `newest`, `deadline_asc`, `deadline_desc` and `title_asc` all use an ID tie-breaker.
- `frontend/src/app` owns routing, styles and the TanStack Query client. Pages compose catalog filters and opportunity components. The URL drives search, filters, sort and page. Use the generated API types and shared HTTP client. See [design tokens and components](DESIGN.md) for `AppLayout`, `Button`, status feedback and cards.
- `core` maps errors to the shared `{error:{code,message,fields?}}` shape. Validation uses 422. Public absence uses 404. Requests and cross-origin methods are limited. Extend CORS to allow POST only where Phase B operators actually need cross-origin submissions.

## Phase B integration

### OS-06 and OS-07

Add a separate Submissions domain with UUID, proposed opportunity data, optional submitter email, pending/approved/rejected state, moderation notes, nullable published opportunity reference and timestamps. New records start pending. Validate HTTP(S) links and size, add abuse controls and keep contact details and moderation notes private. Add models to Alembic discovery.

The moderator CLI should acquire a row lock or use an equivalent guarded transition for concurrent or repeated approvals. The outer command creates one async session and one transaction. Build an `OpportunityInput` from reviewed metadata and call `OpportunityService.add_published` within that shared transaction. The service stages the record and returns it for the caller to read after a flush. Flush to obtain the ID, attach it to the submission, then commit once. Roll back both writes on failure. Never update the Opportunities repository or ORM directly from Submissions. Use application errors to handle duplicate slugs and invalid transitions. Keep publication and human verification separate.

### OS-08

Add `GET /api/v1/deadlines` in Opportunities with an explicit bounded date window over fixed, published deadlines and a separate collection for published rolling entries. Exclude expired entries by default and preserve UTC semantics. Extend catalog and details with device-local save controls. Store a versioned list of stable IDs or slugs in localStorage and use recurring catalog/detail requests to resolve them. Handle withdrawn or unavailable entries and show a dedicated Saved page.

### OS-09

Add an Exports module. Extend the public Opportunities service with bounded or streaming public projections for larger extracts. Use its published visibility rules. Define `GET /api/v1/export/json` and `GET /api/v1/export/csv` with content types, download names, export date and licensing/attribution metadata. Include demo and verification flags. Keep submission emails, internal notes and unpublished records out. Neutralize spreadsheet formulas in CSV cells. Explain schema, attribution, licensing and reuse on the Open Data page.

### OS-10

Expand the dataset using short original summaries with official links and record actual maintainer verification. Recheck integration, deployment, accessibility, privacy, DPG safeguards and advisory scans. Update OpenAPI, [demo](DEMO.md), [pitchdeck outline](PITCHDECK.md), [AI usage](AI_USAGE.md), changelog and team contribution evidence. Close any verification blockers before release. See the [DPG assessment](DPG.md) for remaining open-data and moderation requirements.

## Ready-to-use agent prompt

> Read the root and nested AGENTS.md, backlog, this handoff, architecture, design, API and verification docs. Inspect Git state and the working implementation. Implement OS-06 through OS-10 only. Preserve the modular monolith, transaction boundaries, public/private separation, application design and existing behavior. Commit each meaningful feature or logical unit separately using the existing author identity. Run the relevant PostgreSQL, frontend, Compose and browser checks. Update docs, OpenAPI, backlog, AI usage and honest team evidence as you work.
