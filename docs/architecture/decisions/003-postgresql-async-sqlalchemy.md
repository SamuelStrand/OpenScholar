# ADR-003 · PostgreSQL and asynchronous SQLAlchemy

## Context

The catalog needs persistent data, constraints, stable timestamps and integration checks.

## Decision

Use PostgreSQL 16, SQLAlchemy 2.0 async sessions, asyncpg and Alembic.

## Alternatives

Considered SQLite and synchronous sessions.

## Consequences

Tests need a disposable PostgreSQL database. Migrations run explicitly and transactions stay local.

## Status

Implemented.
