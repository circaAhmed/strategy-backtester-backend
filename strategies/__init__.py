from __future__ import annotations

from typing import Callable

import pandas as pd

from . import (
    all_weather,
    bogleheads,
    buy_and_hold,
    dca_vs_lump,
    dividend_aristocrats,
    market_timing,
    momentum,
    sixty_forty,
)


StrategyFn = Callable[[pd.DataFrame], pd.Series]


STRATEGY_REGISTRY: dict[str, StrategyFn] = {
    "sp500": buy_and_hold.compute,
    "sixty_forty": sixty_forty.compute,
    "bogleheads": bogleheads.compute,
    "dividend_aristocrats": dividend_aristocrats.compute,
    "momentum": momentum.compute,
    "dca": dca_vs_lump.compute,
    "all_weather": all_weather.compute,
    "market_timing": market_timing.compute,
}

STRATEGY_TICKERS: dict[str, list[str]] = {
    "sp500": ["SPY"],
    "sixty_forty": ["SPY", "AGG"],
    "bogleheads": ["VTI", "VXUS", "BND"],
    "dividend_aristocrats": ["NOBL"],
    "momentum": momentum.SECTOR_TICKERS,
    "dca": ["SPY"],
    "all_weather": ["SPY", "TLT", "IEF", "GLD", "GSG"],
    "market_timing": ["SPY", "SHV"],
}
