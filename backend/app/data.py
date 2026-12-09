"""Historical bar data. Yahoo Finance for now; swap the provider behind `load_bars`."""

from __future__ import annotations

import time
from typing import Literal, TypedDict

import pandas as pd
import yfinance as yf

Symbol = Literal["ES", "NQ"]
Interval = Literal["5m", "1h"]

# Yahoo continuous front-month tickers. Prices are not back-adjusted across rolls.
TICKERS: dict[Symbol, str] = {"ES": "ES=F", "NQ": "NQ=F"}
# Longest history Yahoo serves for each interval.
PERIODS: dict[Interval, str] = {"5m": "60d", "1h": "730d"}
CACHE_SECONDS = 300


class Bar(TypedDict):
    time: int
    open: float
    high: float
    low: float
    close: float
    volume: float


_cache: dict[tuple[str, str], tuple[float, list[Bar]]] = {}


def frame_to_bars(df: pd.DataFrame) -> list[Bar]:
    """Convert a yfinance OHLCV frame to sorted bars with UTC epoch-second times."""
    if df.empty:
        return []
    if isinstance(df.columns, pd.MultiIndex):
        df = df.droplevel(1, axis=1)
    df = df.dropna(subset=["Open", "High", "Low", "Close"]).sort_index()
    index = pd.DatetimeIndex(df.index)
    index = index.tz_localize("UTC") if index.tz is None else index.tz_convert("UTC")
    seconds = index.as_unit("s").asi8
    cols = {c: df[c].to_numpy(dtype=float) for c in ("Open", "High", "Low", "Close", "Volume")}
    return [
        Bar(
            time=int(t),
            open=float(cols["Open"][i]),
            high=float(cols["High"][i]),
            low=float(cols["Low"][i]),
            close=float(cols["Close"][i]),
            volume=float(cols["Volume"][i]),
        )
        for i, t in enumerate(seconds)
    ]


def fetch_frame(symbol: Symbol, interval: Interval) -> pd.DataFrame:
    frame: pd.DataFrame | None = yf.download(
        TICKERS[symbol],
        period=PERIODS[interval],
        interval=interval,
        auto_adjust=False,
        progress=False,
        threads=False,
    )
    return frame if frame is not None else pd.DataFrame()


def load_bars(symbol: Symbol, interval: Interval) -> list[Bar]:
    key = (symbol, interval)
    cached = _cache.get(key)
    if cached and time.monotonic() - cached[0] < CACHE_SECONDS:
        return cached[1]
    bars = frame_to_bars(fetch_frame(symbol, interval))
    if not bars:
        # yfinance returns an empty frame on network or upstream errors; don't cache that.
        raise RuntimeError(f"No data returned for {symbol} {interval}")
    _cache[key] = (time.monotonic(), bars)
    return bars
