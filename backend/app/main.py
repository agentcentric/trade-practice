from __future__ import annotations

import os

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app import data

app = FastAPI(title="trade-practice API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o for o in os.environ.get("CORS_ORIGINS", "http://localhost:5173").split(",") if o],
    # Preview frontends get one URL per PR, e.g. https://pr-12.trade-practice-2nk.pages.dev
    allow_origin_regex=os.environ.get("CORS_ORIGIN_REGEX") or None,
    allow_methods=["GET"],
)


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/bars")
def bars(symbol: data.Symbol = "ES", interval: data.Interval = "5m") -> dict[str, object]:
    try:
        result = data.load_bars(symbol, interval)
    except Exception as exc:  # provider errors become a clean 502
        raise HTTPException(status_code=502, detail="Data provider failed") from exc
    return {"symbol": symbol, "interval": interval, "bars": result}
