# ADR-001 · Modular monolith

## Context

Two developers need independently maintainable business capabilities and one small deployment.

## Decision

Run one API and one database while keeping explicit domain boundaries.

## Alternatives

Considered microservices and a flat single-layer API.

## Consequences

Local atomic transactions and simpler operations. Release cadence remains shared.

## Status

Implemented with the Opportunities module.
