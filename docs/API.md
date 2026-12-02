# API reference

Base URL for local FastAPI is `http://127.0.0.1:8000`. The frontend proxies `/api/*` and `/health` on its own origin. Open Swagger at `/docs` on the backend. The live schema at `/openapi.json` is checked in as [openapi.json](openapi.json).

## Phase A endpoints

| Method and path | Behavior |
| --- | --- |
| `GET /health` | Database connectivity probe. Returns 200 when PostgreSQL responds and 503 when unavailable |
| `GET /api/v1/opportunities` | Paged public opportunity cards |
| `GET /api/v1/opportunities/{slug}` | Public details with description, eligibility, funding and attribution links |
| `GET /api/v1/categories` | All supported category values and labels |
| `GET /api/v1/filters` | Country values from published rows and allowed categories, education levels and funding types |
| `GET /api/v1/stats` | Counts for `published`, `available`, `verified`, `demo` and distinct published `countries` |
| `GET /docs`, `GET /openapi.json` | Swagger UI and machine-readable API specification |

Summary entries include ID, slug, title, organization, category, country, education level, funding type, deadline, rolling flag, deadline status, verification status and demo flag. Detail entries add description, eligibility, funding details, application URL, source URL and last verified timestamp. Both use explicit public schemas. Only published entries appear in public queries and counts. Published expired details stay reachable via their slug.

## Query parameters

| Parameter | Values and defaults |
| --- | --- |
| `q` | Up to 200 characters. Each whitespace-separated term must match a case-insensitive substring of title, organization or description. Wildcards are literal |
| `category` | `scholarship`, `grant`, `internship`, `exchange`, `fellowship`, `summer_school` |
| `country` | Case-insensitive exact match against a country label |
| `education_level` | `undergraduate`, `graduate`, `doctoral`, `any`. Each option matches its stored value |
| `funding_type` | `fully_funded`, `partially_funded`, `self_funded`, `unspecified` |
| `deadline_from`, `deadline_to` | Inclusive timezone-aware ISO 8601 bounds. Bounds select fixed-deadline entries |
| `include_expired` | Defaults to false |
| `sort` | `newest` (default), `deadline_asc`, `deadline_desc`, `title_asc`. All use ascending ID as a tie-breaker. Undated entries sort last by deadline |
| `page` | 1–1,000,000, defaults to 1 |
| `page_size` | 1–100, API defaults to 20. The web catalog requests 8 by default |

The response contains `items`, `total`, `page`, `page_size`, and `total_pages`. Zero matches yield zero pages. An offset past the last page returns empty items and preserves total and page metadata.

Fixed deadlines are compared as UTC instants. A date strictly earlier than the current instant is expired. A null deadline with `is_rolling: true` is rolling. The same null with `is_rolling: false` is unknown. The default listing retains both. `available` is the count of published records that satisfy the default deadline visibility, including unknown deadlines. Confirm dates on the source before applying. Stats counts can overlap, for example a demo record is also published.

## Observed examples

`GET /health`

```json
{"status":"ok","database":"ok"}
```

`GET /api/v1/opportunities?q=central%20asia&page_size=1` after importing the demo fixture. The UUID varies by import.

```json
{
  "items": [{
    "id": "f62d466a-dac7-439b-b99a-b9cbfdfce9bd",
    "slug": "central-asia-field-research-grant",
    "title": "Central Asia Field Research Grant",
    "organization": "Steppe Studies Foundation",
    "category": "grant",
    "country": "Kazakhstan",
    "education_level": "graduate",
    "funding_type": "partially_funded",
    "deadline": "2027-03-12T23:59:59Z",
    "is_rolling": false,
    "deadline_status": "upcoming",
    "verification_status": "unverified",
    "is_demo": true
  }],
  "total": 1, "page": 1, "page_size": 1, "total_pages": 1
}
```

`GET /api/v1/opportunities/missing` yields 404.

```json
{"error":{"code":"opportunity_not_found","message":"The requested opportunity does not exist."}}
```

FastAPI request validation is wrapped as a 422 response with `error.code: "validation_error"`, a general `message`, and a `fields` array. Each field has `location`, `message` and `type`. Invalid raw input is omitted. Request bounds use 413 for a body above 64 KiB by default and 414 for a query above 8 KiB.

## Phase B

Planned routes are `GET /api/v1/deadlines`, `POST /api/v1/submissions`, `GET /api/v1/export/csv` and `GET /api/v1/export/json`. See [handoff](HANDOFF.md) for module boundaries.

Regenerate OpenAPI with `python -m app.cli export-openapi ../docs/openapi.json` from `backend/`, then run `npm run generate:api` from `frontend/`.
