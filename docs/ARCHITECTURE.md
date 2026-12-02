# Architecture

```mermaid
flowchart LR
    Browser --> React
    React -->|same-origin HTTP| FastAPI
    FastAPI --> Router
    Router --> Service
    Service --> Repository
    Repository --> PostgreSQL
```

The monorepo contains the deployable API in `backend/`, the React and Nginx frontend in `frontend/`, catalog fixtures under `data/` and project evidence in `docs/`. A modular monolith keeps cross-domain transactions local and deploys as one API process with one PostgreSQL database.

## Backend and database

`app/api/v1` aggregates business routers. The Opportunities module owns model, validation, public responses, catalog reads and CLI import. Routers validate and call services. Services coordinate use cases and map explicit public fields. Repositories execute parameterized SQL. Core owns settings, startup, CORS, request bounds and response errors. Shared code holds pagination and the SQLAlchemy metadata registry is in `app/db`.

SQLAlchemy uses an async engine with request-scoped sessions. UUIDs identify records and timezone-aware timestamps persist in PostgreSQL. Alembic owns schema changes and imports each implemented model. Constraints cover slugs, enums, rolling deadlines, verification and HTTP(S) link protocols. Indexes cover visibility/deadlines, visibility/creation and catalog facets. Keyword matches are case-insensitive substrings, with bound parameters and wildcard escaping. The page query returns a consistent count and slice in one statement.

Repositories can flush and never commit independently. CLI import owns one transaction and uses PostgreSQL conflict handling.

Phase B adds two modules. Submissions owns the private queue: model, public intake schema, rate-limited router, and a `ModerationService` for CLI review. Approval runs in one session and transaction: it locks the submission row, builds an `OpportunityInput`, calls `OpportunityService.add_published`, flushes to obtain the new ID, links it, and commits once. Submissions never touches the Opportunities repository or ORM directly. Exports owns the download endpoints and reads only `OpportunityService.public_extract`, so publication rules apply before serialization. Opportunities also gained the deadline calendar and the `mark_verified` use case. It has no dependency on either new module.

## Frontend and deployment

App providers and routes compose pages, pages compose features (catalog filters, opportunities, saved, deadlines, submissions), and shared modules supply layout, client and UI primitives. TanStack Query manages server state. The URL stores search, filters, sorting, pagination and the calendar month. Saved slugs live in versioned localStorage behind `useSyncExternalStore` and sync across tabs. TypeScript response types are generated from the actual OpenAPI schema. Vite proxies API calls in development. Nginx serves the production SPA and proxies API and health requests to FastAPI. Compose provides persistent PostgreSQL storage. Apply migrations explicitly. Swagger UI requests its assets from a CDN. OpenAPI JSON is available directly from the API.

## Verification and trade-offs

Pytest covers rules and PostgreSQL behavior in a disposable database. Vitest and Testing Library cover user interactions and API states. CI runs lint, type checks, build, migrations, tests and advisory scans. Browser smoke checks exercise the actual services and demo data.

Bound queries, validated external links, explicit origins, limited requests and public response schemas protect common paths. No arbitrary link fetching occurs. Public hosting still needs TLS, operational monitoring and a review of request limits, retention and security controls. Submissions have a per-client in-memory rate limit, a honeypot and the request-size bound. Moderation is CLI-only, so there is no public admin surface ([ADR-008](architecture/decisions/008-in-memory-submission-limit.md)). Offset pagination and substring search are suitable for the initial catalog. At much larger volumes, reassess search indexing and pagination based on query plans. A live catalog cannot guarantee consistent ordering across separate page requests when records change.
