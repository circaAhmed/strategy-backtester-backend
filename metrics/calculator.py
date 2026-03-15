from __future__ import annotations

import math
from dataclasses import dataclass

import pandas as pd


TRADING_DAYS = 252


@dataclass(frozen=True)
class Metrics:
    total_return: float
    cagr: float
    max_drawdown: float
    sharpe: float
    sortino: float
    volatility: float

    def as_dict(self) -> dict[str, float]:
        return {
            "total_return": self.total_return,
            "cagr": self.cagr,
            "max_drawdown": self.max_drawdown,
            "sharpe": self.sharpe,
            "sortino": self.sortino,
            "volatility": self.volatility,
        }


def _annualized_rate_to_daily(rate: float) -> float:
    return (1.0 + rate) ** (1.0 / TRADING_DAYS) - 1.0


def compute_metrics(
    series: pd.Series,
    risk_free_rate: float = 0.0,
) -> Metrics:
    values = series.dropna()
    if values.empty:
        raise ValueError("Series is empty, cannot compute metrics.")

    total_return = (values.iloc[-1] / values.iloc[0]) - 1.0
    days = (values.index[-1] - values.index[0]).days
    years = days / 365.25 if days > 0 else 0.0
    cagr = (values.iloc[-1] / values.iloc[0]) ** (1.0 / years) - 1.0 if years > 0 else 0.0

    drawdown = (values / values.cummax()) - 1.0
    max_drawdown = float(drawdown.min())

    returns = values.pct_change().dropna()
    daily_rf = _annualized_rate_to_daily(risk_free_rate)
    excess = returns - daily_rf

    volatility = float(returns.std(ddof=0) * math.sqrt(TRADING_DAYS)) if not returns.empty else 0.0
    sharpe = (
        float(excess.mean() / returns.std(ddof=0) * math.sqrt(TRADING_DAYS))
        if returns.std(ddof=0) != 0
        else 0.0
    )

    downside = excess.where(excess < 0, 0.0)
    downside_std = downside.std(ddof=0)
    sortino = (
        float(excess.mean() / downside_std * math.sqrt(TRADING_DAYS))
        if downside_std and not math.isnan(downside_std)
        else 0.0
    )

    return Metrics(
        total_return=float(total_return),
        cagr=float(cagr),
        max_drawdown=max_drawdown,
        sharpe=sharpe,
        sortino=sortino,
        volatility=volatility,
    )
