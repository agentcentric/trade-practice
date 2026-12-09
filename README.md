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

## Staging setup (one time)

1. Create a Fly.io app: `cd backend && fly apps create trade-practice-api-staging`
2. Create a Cloudflare Pages project named `trade-practice` (Direct Upload).
3. In GitHub, add an Environment named `staging` with secrets
   `FLY_API_TOKEN`, `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID`.

After that, every green merge to `main` deploys to
https://staging.trade-practice.pages.dev.
