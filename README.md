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
2. Create a Cloudflare Pages project named `trade-practice` (Direct Upload). Cloudflare gave it the
   subdomain `trade-practice-2nk.pages.dev` because `trade-practice` was taken.
3. In GitHub, add an Environment named `staging` with secrets
   `FLY_API_TOKEN`, `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID`.

After that, every green merge to `main` deploys to
https://staging.trade-practice-2nk.pages.dev.

## Factory agents

1. Open an issue describing an idea, then add the label `agent:plan`.
   The planner agent comments a spec. Comment on the issue to have it revised.
   For UI changes, also add `ui`: the planner then publishes a clickable mockup at
   `https://mock-N.trade-practice-2nk.pages.dev`, revised along with the spec.
2. When the spec (and mockup) are right, add `agent:approved`. The coding agent (OpenHands)
   implements it and opens a PR from `agent/issue-N`.
3. CI and the reviewer agent run on the PR. You review and merge.
4. Merging deploys to staging.

Set `FACTORY_PAUSED` to `true` under Settings → Secrets and variables → Actions →
Variables to stop all agents.

One-time setup: a GitHub App for the agents (`AGENT_APP_ID` variable and
`AGENT_APP_PRIVATE_KEY` secret) and `VENICE_API_KEY`, all in a GitHub Environment
named `agents`.
