# ADR-006 · CLI moderation

## Context

Phase B needs private, auditable review and publication with two maintainers.

## Decision

Plan a locally operated CLI that updates submission state and catalog publication in one transaction.

## Alternatives

Considered a public admin UI and automated approval.

## Consequences

Maintainers need deployment access and documented operational steps. A public admin surface is avoided.

## Status

Accepted and implemented in OS-07 (`python -m app.cli submissions …`). Row locking makes repeated or concurrent approvals safe.
