from __future__ import annotations

import pandas as pd

from .base import StrategyConfig


def compute(prices: pd.DataFrame, config: StrategyConfig | None = None) -> pd.Series:
    cfg = config or StrategyConfig()
    if "NOBL" not in prices.columns:
        raise ValueError("NOBL price series required for Dividend Aristocrats.")
    nobl = prices["NOBL"]
    return cfg.initial_capital * (nobl / nobl.iloc[0])
