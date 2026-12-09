# Notes for agents working in this repo

## What this is
A backtesting platform for stock index futures with a TradingView-style chart.
React + TypeScript frontend (`frontend/`), FastAPI backend (`backend/`).

## Rules
- Work only on your own branch and open a pull request. Never push to `main`.
- Run every check in `factory.yml` for the component you touched before opening a PR.
- Do not edit `.github/`, `AGENTS.md` or `factory.yml`; those need Ryan.
- Never add secrets, API keys or credentials to the repo.

## Domain notes
- Symbols: `ES` (E-mini S&P 500) and `NQ` (E-mini Nasdaq-100), CME futures.
- Data today comes from Yahoo Finance continuous front-month tickers `ES=F` and `NQ=F`.
  These are not back-adjusted across contract rolls, so expect price gaps at roll dates.
- Yahoo limits: 5-minute bars for the last 60 days, 1-hour bars for the last 730 days.
- Bar times are UTC seconds since epoch throughout the API and the frontend.
- Futures trade nearly 24 hours, Sunday evening to Friday afternoon US Central time,
  with a daily one-hour break; expect gaps there, not errors.
