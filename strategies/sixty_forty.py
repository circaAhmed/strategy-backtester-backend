from __future__ import annotations

import pandas as pd

from .base import StrategyConfig, first_trading_days, rebalance_portfolio


def compute(prices: pd.DataFrame, config: StrategyConfig | None = None) -> pd.Series:
    cfg = config or StrategyConfig()
    required = ["SPY", "AGG"]
    if any(t not in prices.columns for t in required):
        raise ValueError("SPY and AGG price series required for 60/40 strategy.")

    weights = {"SPY": 0.60, "AGG": 0.40}
    rebalance_dates = first_trading_days(prices.index, "Y")
    return rebalance_portfolio(prices[required], weights, rebalance_dates, cfg.initial_capital)
