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

Repositories can flush and never commit independently. CLI import owns one transaction and uses PostgreSQL conflict handling. Phase B approval must use the same session across submissions and publication, and commit once. Exports use the public query interface, with publication rules applied before serialization. Opportunities has no dependency on future modules.

## Frontend and deployment

App providers and routes compose pages, pages compose catalog features, and shared modules supply layout, client and UI primitives. TanStack Query manages server state. The URL stores search, filters, sorting and pagination. TypeScript response types are generated from the actual OpenAPI schema. Vite proxies API calls in development. Nginx serves the production SPA and proxies API and health requests to FastAPI. Compose provides persistent PostgreSQL storage. Apply migrations explicitly. Swagger UI requests its assets from a CDN. OpenAPI JSON is available directly from the API.

## Verification and trade-offs

Pytest covers rules and PostgreSQL behavior in a disposable database. Vitest and Testing Library cover user interactions and API states. CI runs lint, type checks, build, migrations, tests and advisory scans. Browser smoke checks exercise the actual services and demo data.

Bound queries, validated external links, explicit origins, limited requests and public response schemas protect common paths. No arbitrary link fetching occurs. Public hosting still needs TLS, operational monitoring and a review of request limits, retention and security controls. Phase B needs abuse handling and private moderation. Offset pagination and substring search are suitable for the initial catalog. At much larger volumes, reassess search indexing and pagination based on query plans. A live catalog cannot guarantee consistent ordering across separate page requests when records change.
