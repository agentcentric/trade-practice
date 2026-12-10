# trade-practice

Backtesting platform for stock index futures, built as the first product of the
`factory` repo's agent pipeline.

## Run locally

```sh
# backend, on http://localhost:8000
cd backend && uv sync && uv run uvicorn app.main:app --reload

# frontend, on http://localhost:5173 (proxies /api to the backend)
cd frontend && npm install && npm run dev
```

## Environments

| Environment | When it deploys | Frontend | Backend |
| --- | --- | --- | --- |
| preview | Every PR push | `https://pr-N.trade-practice-2nk.pages.dev` | `trade-practice-api-staging` (shared, newest PR wins) |
| production | After CI passes on `main` and Ryan approves the run | `https://trade-practice-2nk.pages.dev` | `trade-practice-api` |

Cloudflare named the Pages project's subdomain `trade-practice-2nk` because
`trade-practice` was taken. The preview backend reuses the Fly app first created for
staging.

One-time setup: GitHub Environments `preview` and `production`, each with
`FLY_API_TOKEN` (a deploy token for that environment's Fly app),
`CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID`. `production` has Ryan as a
required reviewer.
