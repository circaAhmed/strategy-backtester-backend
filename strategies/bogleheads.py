from __future__ import annotations

import pandas as pd

from .base import StrategyConfig, first_trading_days, rebalance_portfolio


def compute(prices: pd.DataFrame, config: StrategyConfig | None = None) -> pd.Series:
    cfg = config or StrategyConfig()
    required = ["VTI", "VXUS", "BND"]
    if any(t not in prices.columns for t in required):
        raise ValueError("VTI, VXUS, and BND price series required for Bogleheads.")

    weights = {"VTI": 0.50, "VXUS": 0.30, "BND": 0.20}
    rebalance_dates = first_trading_days(prices.index, "Y")
    return rebalance_portfolio(prices[required], weights, rebalance_dates, cfg.initial_capital)
