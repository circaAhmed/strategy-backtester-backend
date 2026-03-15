from __future__ import annotations

import pandas as pd

from .base import StrategyConfig, first_trading_days, rebalance_portfolio


def compute(prices: pd.DataFrame, config: StrategyConfig | None = None) -> pd.Series:
    cfg = config or StrategyConfig()
    required = ["SPY", "TLT", "IEF", "GLD", "GSG"]
    if any(t not in prices.columns for t in required):
        raise ValueError("SPY, TLT, IEF, GLD, GSG price series required for All-Weather.")

    weights = {"SPY": 0.30, "TLT": 0.40, "IEF": 0.15, "GLD": 0.075, "GSG": 0.075}
    rebalance_dates = first_trading_days(prices.index, "Y")
    return rebalance_portfolio(prices[required], weights, rebalance_dates, cfg.initial_capital)
