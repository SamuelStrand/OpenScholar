# ADR-007 · Device-local saved opportunities

## Context

Students need a shortlist with account-free access.

## Decision

Plan browser localStorage of versioned opportunity identifiers.

## Alternatives

Considered server-side saves and cookies.

## Consequences

Saves persist in one browser and cannot be synchronized across devices in the MVP.

## Status

Accepted and implemented in OS-08. The stored value is `{"version": 1, "slugs": [...]}`, capped at 100 validated slugs.
