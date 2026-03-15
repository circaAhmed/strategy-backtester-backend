from __future__ import annotations

import pandas as pd

from .base import StrategyConfig


SMA_WINDOW = 200


def compute(prices: pd.DataFrame, config: StrategyConfig | None = None) -> pd.Series:
    cfg = config or StrategyConfig()
    required = ["SPY", "SHV"]
    if any(t not in prices.columns for t in required):
        raise ValueError("SPY and SHV price series required for Market Timing strategy.")

    spy = prices["SPY"]
    shv = prices["SHV"]
    sma = spy.rolling(window=SMA_WINDOW, min_periods=SMA_WINDOW).mean()
    # Use yesterday's signal to avoid look-ahead bias.
    signal = (spy > sma).shift(1).fillna(False)

    returns = prices[required].pct_change().fillna(0.0)
    strategy_returns = returns["SPY"].where(signal, returns["SHV"])
    return cfg.initial_capital * (1.0 + strategy_returns).cumprod()
