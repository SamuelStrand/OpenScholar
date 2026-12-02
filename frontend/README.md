# OpenScholar frontend

Use Node 24. Run `npm ci` and `npm run dev` from this directory. The dev server proxies `/api` and `/health` to the backend at port 8000. Set `OPEN_SCHOLAR_PROXY_TARGET` if your backend listens elsewhere. Deployment uses Nginx with an SPA fallback and a same-origin API proxy.

The catalog and its controls live in `src/features/`. Pages compose these features and shared primitives. To refresh API types, export the backend's actual schema to `docs/openapi.json`, then run `npm run generate:api`. Keep any manually named aliases in sync with the generated types.

Run `npm run lint`, `npm run typecheck`, `npm test` and `npm run build`. Component tests mock fetch. Follow the [demo flow](../docs/DEMO.md) against the live API for integration verification and the [design reference](../docs/DESIGN.md) for UI work.
