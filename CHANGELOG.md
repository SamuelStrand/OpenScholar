# Changelog

## Unreleased

### Phase B

- Added account-free community suggestions (`POST /api/v1/submissions`) with a private pending queue, per-client rate limiting and a honeypot.
- Added CLI moderation: list, show, approve and reject. Approval publishes atomically and refuses repeats. Verification is recorded separately with `verify-opportunity`.
- Added the deadline calendar API and a month view with separate rolling entries.
- Added device-local saved listings and a Saved page.
- Added CSV and JSON downloads with CC0 license, attribution and formula-safe CSV cells, plus an Open data page.
- Added seven official-source programmes to the starter dataset.
- Nginx forwards `X-Real-IP` for rate limiting. The Compose stack now has a verified startup.

### Phase A

- Established contribution, governance, privacy, security and data policies alongside Phase A and Phase B ownership.
- Added the FastAPI public catalog, PostgreSQL migration, idempotent fixture import and versioned API.
- Added the responsive React catalog, URL-driven search and filtering, details and About.
- Added Compose, CI, dependency scanning, automated tests and Phase B handoff documentation.
