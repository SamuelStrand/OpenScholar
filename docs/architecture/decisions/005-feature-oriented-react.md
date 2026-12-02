# ADR-005 · Feature-oriented React

## Context

Both developers need coherent front-to-back feature ownership.

## Decision

Layer app, pages, features and shared modules. Use TanStack Query for server state and URL parameters for catalog state.

## Alternatives

Considered a global store and pages owning all data fetching.

## Consequences

Routes remain shareable and reusable UI stays independent of domains.

## Status

Implemented for catalog and details.
