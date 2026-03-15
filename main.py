from __future__ import annotations

import os

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from data.fetcher import FetchConfig, fetch_prices
from metrics.calculator import compute_metrics
from strategies import STRATEGY_REGISTRY, STRATEGY_TICKERS


app = FastAPI(title="Strategy Backtester API")

origins_raw = os.getenv("FRONTEND_ORIGINS", "http://localhost:3000,http://localhost:3001")
origins = [origin.strip() for origin in origins_raw.split(",") if origin.strip()]
allow_all = origins_raw.strip() == "*"

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if allow_all else origins,
    allow_credentials=not allow_all,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/backtest")
def backtest(
    strategies: str = Query("sp500,sixty_forty,bogleheads,dividend_aristocrats,momentum,dca,all_weather,market_timing"),
    start: str = Query("2016-03-14"),
    end: str = Query("2026-03-14"),
) -> dict[str, dict]:
    requested = [s.strip() for s in strategies.split(",") if s.strip()]
    if not requested:
        raise HTTPException(status_code=400, detail="No strategies requested.")

    unknown = [s for s in requested if s not in STRATEGY_REGISTRY]
    if unknown:
        raise HTTPException(status_code=400, detail=f"Unknown strategies: {unknown}")

    tickers = sorted({t for s in requested for t in STRATEGY_TICKERS[s]})
    prices = fetch_prices(FetchConfig(start=start, end=end, tickers=tickers))

    curves: dict[str, dict[str, float]] = {}
    metrics: dict[str, dict[str, float]] = {}
    for key in requested:
        series = STRATEGY_REGISTRY[key](prices)
        curves[key] = {idx.strftime("%Y-%m-%d"): float(val) for idx, val in series.items()}
        metrics[key] = compute_metrics(series).as_dict()

    return {"curves": curves, "metrics": metrics}
