# Team

| Developer | GitHub | Feature ownership | Points |
| --- | --- | --- | ---: |
| Emil Kalimullin | [SamuelStrand](https://github.com/SamuelStrand) | OS-01–OS-05. Foundation, infrastructure, API and UI catalog, testing and handoff | 25 |
| Mikhail (Misha) Bulushev | [mihailaexx](https://github.com/mihailaexx) | OS-06–OS-10. Submissions, moderation, calendar, saves, exports, dataset and release across backend and frontend | 25 |

Story points estimate relative effort.

Phase A work was completed locally on Emil’s behalf with Codex assistance, using the repository’s existing Git author identity. See [AI usage](AI_USAGE.md) and [verification](VERIFICATION.md). Phase B was implemented by Misha with Claude Code assistance, under his own Git identity on the `feat/phase-b` branch, and submitted as a pull request for Emil to review.

| Local commit | Evidence |
| --- | --- |
| `1b69c07` | Project foundation, contribution and governance policies |
| `186f4d2` | FastAPI bootstrap and database infrastructure |
| `deb12a9` | React foundation, Compose, backend and frontend workflows |
| `a6a4d08` | Catalog domain, migration, public API, datasets and backend tests |
| `cafed11` | Catalog UI, search state, generated types and interaction tests |
| `f6d8c85` | Details, About, missing-page views and tests |
| `fd82937` | Dependency audits and safe HTTP error handling |
| `938e8ff` | Keyboard focus fix for deadline filters |

### Phase B (Misha)

| Commit | Evidence |
| --- | --- |
| `42be6ed` | OS-06. Submissions domain, migration, rate limit, honeypot, Nginx client IP |
| `fae64bd` | OS-07. Moderation CLI, atomic approval, separate verification |
| `893d6c4` | OS-08. Deadline calendar API |
| `8750ff5` | OS-09. CSV/JSON exports, OpenAPI and generated types |
| `b2237e0` | OS-06/08/09. Suggest, Deadlines, Saved and Open data pages, with tests |
| `26e9cf2` | OS-10. Seven official-source programmes and dataset test |

The final documentation and verification commit follows these. Run `git log --oneline` for the full history.
