# ADR-008 · In-memory submission rate limit

## Context

Account-free submissions need basic abuse control without adding infrastructure, accounts or third-party CAPTCHA services that would track users.

## Decision

Limit submissions per client with an in-process sliding window (default 10 per hour), add a hidden honeypot field, and rely on the existing 64 KiB body limit. Key on the socket address, or on a header such as `X-Real-IP` only when `CLIENT_IP_HEADER` names it and a trusted proxy sets it. Manual review remains the main safeguard, because nothing publishes without a maintainer.

## Alternatives

Considered Redis or PostgreSQL-backed counters, CAPTCHA services and requiring email confirmation.

## Consequences

Limits reset on restart and apply per worker. Deployments with several workers or replicas need a shared store. The client address is held in memory only. Trusting a forwarded header without a proxy that overwrites it would let clients choose their own key.

## Status

Accepted for OS-06.
