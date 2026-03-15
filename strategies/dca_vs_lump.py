from __future__ import annotations

import pandas as pd

from .base import StrategyConfig


MONTHLY_CONTRIBUTION = 1_000.0


def compute(prices: pd.DataFrame, config: StrategyConfig | None = None) -> pd.Series:
    if "SPY" not in prices.columns:
        raise ValueError("SPY price series required for DCA strategy.")

    spy = prices["SPY"]
    first_date = spy.index[0]
    month_starts = spy.resample("MS").first().index
    future_starts = [d for d in month_starts if d > first_date]
    monthly_dates = [first_date] + future_starts
    monthly_dates = set(monthly_dates[:120])

    shares = 0.0
    values: list[float] = []
    for date in spy.index:
        if date in monthly_dates:
            shares += MONTHLY_CONTRIBUTION / spy.loc[date]
        values.append(float(shares * spy.loc[date]))

    return pd.Series(values, index=spy.index)
