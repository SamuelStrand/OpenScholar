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

## Phase B endpoints

| Method and path | Behavior |
| --- | --- |
| `POST /api/v1/submissions` | Queue an account-free suggestion. Returns 202 with `{id, status: "pending", message}`. Never publishes directly |
| `GET /api/v1/deadlines?start=…&end=…` | Published fixed deadlines in `[start, end)` and published rolling entries, as separate lists |
| `GET /api/v1/export/json` | Every published record with a `metadata` block |
| `GET /api/v1/export/csv` | The same records as UTF-8 CSV |

### Submissions

The body has the catalog fields `title`, `organization`, `description`, `category`, `country`, `education_level`, `funding_type`, `funding_details`, `eligibility`, `application_url`, `source_url`, plus optional `deadline` (timezone-aware, not in the past), `is_rolling` and `submitter_email`. Unknown fields such as `publication_status` are rejected. Links must be HTTP(S) without credentials and are never fetched. A rolling entry cannot have a deadline. The hidden `website` field is a honeypot: when it is filled the API answers 202 but stores nothing.

Each client may send `SUBMISSION_RATE_LIMIT` requests (default 10) per `SUBMISSION_RATE_WINDOW_SECONDS` (default 3600). Further requests get 429 `rate_limited` with `Retry-After`. The limiter is in process memory, so it resets on restart and counts per worker. It keys on the socket address, or on the `CLIENT_IP_HEADER` value when a trusted proxy sets it. Compose's Nginx sets `X-Real-IP`.

### Deadline calendar

`start` and `end` are required timezone-aware ISO 8601 instants, with `start < end` and a span of at most 400 days. `fixed` is ordered by deadline then ID. Expired deadlines are excluded unless `include_expired=true`. Unknown deadlines are omitted. `rolling` is ordered by title. Each list holds at most 500 entries, and `truncated` reports when more matched. Items use the summary schema.

### Downloads

Both downloads contain every published record ordered by slug, including expired ones marked by `deadline_status`, with the detail schema fields, up to 10,000 records. The response sets `Content-Disposition: attachment; filename="openscholar-opportunities-YYYY-MM-DD.(csv|json)"`, `Link: <CC0 URL>; rel="license"`, `X-Export-Date` and `X-Record-Count`.

JSON `metadata` contains `title`, `exported_at`, `record_count`, `truncated`, `license {name: "CC0-1.0", url}`, `attribution`, `notice`, `source` and `schema_url`. The CSV starts with a UTF-8 BOM and a header row in detail-schema order. Booleans are `true`/`false`, and empty values are blank. Any cell starting with `=`, `+`, `-`, `@`, tab, CR or LF is prefixed with an apostrophe so spreadsheets do not evaluate it.

Submissions, submitter email, moderation notes and unpublished records never appear in any public response.

## Operator CLI

Run from `backend/` (or `docker compose exec backend …`) with `DATABASE_URL` set.

| Command | Effect |
| --- | --- |
| `python -m app.cli submissions list [--status pending\|approved\|rejected\|all] [--limit N]` | Oldest first |
| `python -m app.cli submissions show <id>` | All fields, including private contact and notes |
| `python -m app.cli submissions approve <id> [--slug S] [--note N]` | Publish as an unverified opportunity and link it |
| `python -m app.cli submissions reject <id> [--note N]` | Close without publishing |
| `python -m app.cli verify-opportunity <slug>` | Record a maintainer source check with the current timestamp |

Each command runs in one transaction. Approval locks the submission row, so repeated or concurrent approvals publish once. A taken slug, a reviewed submission or a missing ID ends with an error and exit code 1, and nothing is written.

Regenerate OpenAPI with `python -m app.cli export-openapi ../docs/openapi.json` from `backend/`, then run `npm run generate:api` from `frontend/`.
