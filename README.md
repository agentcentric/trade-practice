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

## Factory agents

1. Open an issue describing an idea, then add the label `agent:plan`.
   The planner agent comments a spec. Comment on the issue to have it revised.
   For UI changes, also add `ui`: the planner then publishes a clickable mockup at
   `https://mock-N.trade-practice-2nk.pages.dev`, revised along with the spec.
2. When the spec (and mockup) are right, add `agent:approved`. The coding agent (OpenHands)
   implements it and opens a PR from `agent/issue-N`.
3. CI, the reviewer agent and a preview deploy run on the PR. You check the preview
   and merge.
4. Merging deploys to production once you approve the run.

Set `FACTORY_PAUSED` to `true` under Settings → Secrets and variables → Actions →
Variables to stop all agents.

One-time setup: a GitHub App for the agents (`AGENT_APP_ID` variable and
`AGENT_APP_PRIVATE_KEY` secret) and `VENICE_API_KEY`, all in a GitHub Environment
named `agents`.
