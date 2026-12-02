# OpenScholar development instructions

OpenScholar is a KBTU Introduction to Open Source project for account-free discovery of educational opportunities. The assessment rewards a working prototype, real Git history, open-source practices, two traceable full-stack contributions, an oral defense and pitchdeck evidence. Record Codex assistance and actual verification.

Read this file, the nested instructions, [backlog](docs/BACKLOG.md), [handoff](docs/HANDOFF.md), and relevant code. Inspect Git status and history before work. Product, architecture, design, API, team and data policy documents provide context.

The monorepo contains a FastAPI modular monolith in `backend/`, a feature-oriented React application in `frontend/`, original metadata in `data/` and technical documentation in `docs/`. Use Python 3.12, async SQLAlchemy, PostgreSQL 16, Alembic and Pydantic v2. Use React, strict TypeScript, Vite, Tailwind, shadcn/ui conventions, TanStack Query and React Router. Compose runs the three services.

Emil Kalimullin owns OS-01 through OS-05, the foundation and public catalog. Misha owns OS-06 through OS-10, community submissions, moderation, deadlines, browser saves, exports and release. Phase A delivered the PostgreSQL-backed catalog. Phase B delivered submissions, CLI moderation, the deadline calendar, browser saves, public downloads and the expanded official dataset. See the backlog and [verification record](docs/VERIFICATION.md) for current evidence and blockers. Keep work inside the requested phase. Keep business modules independent and integrate through public services. Keep public access account-free and avoid scraping, unnecessary infrastructure and fabricated data.

Use clear names, focused functions and explicit types. Validate input and HTTP(S) links, preserve public/private boundaries, keep credentials outside Git, and never fetch arbitrary user-supplied URLs. Follow the data licensing and attribution policy.

Use feature branches and Conventional Commits. Stage only related work, inspect changes and author identity, run relevant tests and record real results. Keep distinct logical commits and preserve existing history. Push only when authorized. Update the backlog, relevant docs, decisions and AI log alongside features.

A task is done when its normal entry points work, applicable checks have run or their blockers are recorded, docs match the implementation, and changes are committed when Git access permits. Run backend Ruff, PostgreSQL migration and pytest checks, frontend lint, typecheck, tests and build, and Compose/browser checks for integrated changes.
