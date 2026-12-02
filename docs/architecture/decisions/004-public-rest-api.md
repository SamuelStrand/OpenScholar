# ADR-004 · Public REST API and account-free access

## Context

Students need direct access and shareable searches with minimum data collection.

## Decision

Offer read-only versioned endpoints and generated OpenAPI. Keep browsing public.

## Alternatives

Considered mandatory accounts and GraphQL.

## Consequences

Clients can integrate without credentials. Hosting needs public request controls.

## Status

Implemented for the Phase A catalog.
