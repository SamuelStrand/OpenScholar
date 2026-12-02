# Frontend instructions

Follow root AGENTS.md and [the design reference](../docs/DESIGN.md). Keep dependencies flowing from app to pages to features to shared. Use typed API contracts and the shared HTTP client. Keep server state in TanStack Query, catalog controls in the URL and local interactions in React state. Use accessible native elements and shared primitives. Provide meaningful titles, focus states, responsive layouts and actionable status feedback. Keep future Phase B routes out of navigation until implemented.

From `frontend/`, run `npm ci`, `npm run lint`, `npm run typecheck`, `npm test` and `npm run build`. Use isolated request mocks for component tests and the real backend for smoke checks.
