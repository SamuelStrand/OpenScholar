# ADR-002 · Domain-oriented FastAPI

## Context

Catalog, submissions and exports have distinct rules and deadlines.

## Decision

Use an Opportunities module with router, service, repository, ORM and schemas.

## Alternatives

Considered global technical folders and full tactical DDD.

## Consequences

Business changes stay together and dependencies must cross modules via public services.

## Status

Opportunities implemented. Future modules are planned.
