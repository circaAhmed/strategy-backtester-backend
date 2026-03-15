from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

import pandas as pd


INITIAL_CAPITAL = 100_000.0


@dataclass(frozen=True)
class StrategyConfig:
    initial_capital: float = INITIAL_CAPITAL


def first_trading_days(index: pd.DatetimeIndex, freq: str) -> set[pd.Timestamp]:
    series = pd.Series(index=index, data=range(len(index)))
    grouped = series.groupby(index.to_period(freq)).head(1)
    return set(grouped.index)


def rebalance_portfolio(
    prices: pd.DataFrame,
    weights: dict[str, float],
    rebalance_dates: Iterable[pd.Timestamp],
    initial_capital: float = INITIAL_CAPITAL,
) -> pd.Series:
    tickers = list(weights.keys())
    rebalance_set = set(rebalance_dates)

    first_date = prices.index[0]
    first_prices = prices.loc[first_date, tickers]
    holdings = {t: (initial_capital * weights[t]) / first_prices[t] for t in tickers}

    values: list[float] = []
    for date in prices.index:
        prices_today = prices.loc[date, tickers]
        total_value = sum(holdings[t] * prices_today[t] for t in tickers)

        if date in rebalance_set and date != first_date:
            holdings = {
                t: (total_value * weights[t]) / prices_today[t] for t in tickers
            }
            total_value = sum(holdings[t] * prices_today[t] for t in tickers)

        values.append(float(total_value))

    return pd.Series(values, index=prices.index)
