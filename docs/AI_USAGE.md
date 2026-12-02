# AI usage

OpenAI Codex assisted Emil during Phase A. It drafted the repository policies and agent instructions, implemented the FastAPI and React applications and PostgreSQL migration, and created the example data, infrastructure, workflows, tests, OpenAPI and handoff. It researched the market alternatives, the DPG standard and the optional Oxford source entry. It ran the checks and captured the live application screenshots. Local commits use the repository’s configured author identity.

The [verification record](VERIFICATION.md) lists actual results. Compose startup was blocked by a stalled image pull and lack of system-drive space. The optional design checker timed out. The official-source starter listing still requires a maintainer review. Independent human code review has yet to be recorded. Both developers remain responsible for understanding, reviewing, testing and explaining their contributions.

## Phase B

Misha used Claude Code (Anthropic, Claude Opus) during Phase B. It read the handoff and existing code. It implemented the Submissions, moderation, deadline, export and frontend changes and wrote their tests. It read the official scholarship pages for the dataset and wrote the original summaries. It ran the PostgreSQL, Vitest, Compose and browser checks, captured the screenshots, and updated these documents. A separate Claude Code subagent revised the pitch deck slides against the course criteria. Commits are authored by Misha and carry a `Co-Authored-By: Claude` trailer.

Misha decided the publishing workflow (one branch, one pull request) and reviews the changes. AI-read sources are not treated as maintainer verification: every official entry stays `unverified` until a maintainer runs `verify-opportunity` after their own check.

## Pitchdeck disclosure

> We used OpenAI Codex to help implement, test and document Phase A, and Claude Code for Phase B and the deck revision. ChatGPT and Gamma helped draft the original slides. The local verification record distinguishes checks that passed from those the environment blocked. The team remains responsible for review, maintenance and defense of the work.
