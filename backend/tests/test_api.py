import pandas as pd
import pytest
from fastapi.testclient import TestClient

from app import data
from app.main import app

client = TestClient(app)


def sample_frame() -> pd.DataFrame:
    index = pd.DatetimeIndex(["2026-12-08 14:35", "2026-12-08 14:30"], tz="America/New_York")
    return pd.DataFrame(
        {"Open": [2, 1], "High": [3, 2], "Low": [1, 0.5], "Close": [2.5, 1.5], "Volume": [20, 10]},
        index=index,
    )


@pytest.fixture(autouse=True)
def clear_cache() -> None:
    data._cache.clear()


def test_health() -> None:
    assert client.get("/api/health").json() == {"status": "ok"}


def test_frame_to_bars_sorts_and_converts_to_utc() -> None:
    bars = data.frame_to_bars(sample_frame())
    assert [b["time"] for b in bars] == [1796758200, 1796758500]  # 19:30 and 19:35 UTC
    assert bars[0]["open"] == 1.0


def test_bars_endpoint(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[tuple[str, str]] = []

    def fake(symbol: str, interval: str) -> pd.DataFrame:
        calls.append((symbol, interval))
        return sample_frame()

    monkeypatch.setattr(data, "fetch_frame", fake)
    res = client.get("/api/bars", params={"symbol": "NQ", "interval": "1h"})
    assert res.status_code == 200
    assert len(res.json()["bars"]) == 2
    client.get("/api/bars", params={"symbol": "NQ", "interval": "1h"})
    assert calls == [("NQ", "1h")]  # second call served from cache


def test_rejects_unknown_symbol() -> None:
    assert client.get("/api/bars", params={"symbol": "CL"}).status_code == 422


def test_provider_failure_is_502(monkeypatch: pytest.MonkeyPatch) -> None:
    def boom(symbol: str, interval: str) -> pd.DataFrame:
        raise RuntimeError("down")

    monkeypatch.setattr(data, "fetch_frame", boom)
    assert client.get("/api/bars").status_code == 502


def test_empty_provider_result_is_502_and_not_cached(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(data, "fetch_frame", lambda symbol, interval: pd.DataFrame())
    assert client.get("/api/bars").status_code == 502
    assert data._cache == {}


def test_cors_allows_configured_origin() -> None:
    res = client.get("/api/health", headers={"Origin": "http://localhost:5173"})
    assert res.headers["access-control-allow-origin"] == "http://localhost:5173"
