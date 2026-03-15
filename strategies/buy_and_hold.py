from __future__ import annotations

import pandas as pd

from .base import StrategyConfig


def compute(prices: pd.DataFrame, config: StrategyConfig | None = None) -> pd.Series:
    cfg = config or StrategyConfig()
    if "SPY" not in prices.columns:
        raise ValueError("SPY price series required for buy-and-hold strategy.")
    spy = prices["SPY"]
    return cfg.initial_capital * (spy / spy.iloc[0])
