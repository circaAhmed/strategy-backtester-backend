from __future__ import annotations

import pandas as pd

from .base import StrategyConfig, first_trading_days


SECTOR_TICKERS = [
    "XLK",
    "XLF",
    "XLV",
    "XLY",
    "XLP",
    "XLE",
    "XLI",
    "XLB",
    "XLU",
    "XLRE",
    "XLC",
]

LOOKBACK_DAYS = 252
TOP_N = 3


def _select_top_sectors(prices: pd.DataFrame, as_of: pd.Timestamp) -> list[str]:
    history = prices.loc[:as_of].tail(LOOKBACK_DAYS + 1)
    if history.shape[0] < 2:
        available = history.dropna(axis=1, how="all").columns.tolist()
        return available[:TOP_N]

    history = history.dropna(axis=1, how="any")
    if history.empty:
        return []

    total_returns = (history.iloc[-1] / history.iloc[0]) - 1.0
    return total_returns.sort_values(ascending=False).head(TOP_N).index.tolist()


def compute(prices: pd.DataFrame, config: StrategyConfig | None = None) -> pd.Series:
    cfg = config or StrategyConfig()
    if any(t not in prices.columns for t in SECTOR_TICKERS):
        missing = [t for t in SECTOR_TICKERS if t not in prices.columns]
        raise ValueError(f"Missing sector tickers for momentum strategy: {missing}")

    sector_prices = prices[SECTOR_TICKERS]
    rebalance_dates = first_trading_days(sector_prices.index, "Q")

    holdings: dict[str, float] | None = None
    values: list[float] = []

    for date in sector_prices.index:
        if holdings is None or date in rebalance_dates:
            selected = _select_top_sectors(sector_prices, date)
            if not selected:
                raise RuntimeError("Momentum strategy could not select any sectors.")
            weight = 1.0 / len(selected)
            prices_today = sector_prices.loc[date, selected]
            holdings = {
                ticker: (cfg.initial_capital * weight) / prices_today[ticker]
                for ticker in selected
            }

        prices_today = sector_prices.loc[date]
        total_value = sum(holdings[t] * prices_today[t] for t in holdings)
        values.append(float(total_value))

    return pd.Series(values, index=sector_prices.index)
