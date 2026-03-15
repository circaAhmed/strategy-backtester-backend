from __future__ import annotations

import hashlib
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import pandas as pd
import yfinance as yf


DEFAULT_TICKERS = [
    "SPY",
    "AGG",
    "VTI",
    "VXUS",
    "BND",
    "NOBL",
    "GLD",
    "GSG",
]

OPTIONAL_TICKERS = [
    # Additional tickers used by other strategies.
    "TLT",
    "IEF",
    "SHV",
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

DEFAULT_START = "2016-03-14"
DEFAULT_END = "2026-03-14"


@dataclass(frozen=True)
class FetchConfig:
    start: str = DEFAULT_START
    end: str = DEFAULT_END
    tickers: Iterable[str] | None = None
    use_cache: bool = True
    cache_dir: Path | None = None


def _cache_path(cache_dir: Path, start: str, end: str, tickers: list[str]) -> Path:
    tickers_key = ",".join(sorted(tickers))
    tickers_hash = hashlib.md5(tickers_key.encode("utf-8")).hexdigest()[:8]
    filename = f"prices_{start}_{end}_{tickers_hash}.csv"
    return cache_dir / filename


def fetch_prices(config: FetchConfig) -> pd.DataFrame:
    tickers = sorted(set(config.tickers or DEFAULT_TICKERS))
    cache_dir = config.cache_dir or (Path(__file__).resolve().parent / "cache")
    cache_dir.mkdir(parents=True, exist_ok=True)

    cache_file = _cache_path(cache_dir, config.start, config.end, tickers)
    if config.use_cache and cache_file.exists():
        cached = pd.read_csv(cache_file, index_col=0, parse_dates=True)
        return cached[tickers]

    data = yf.download(
        tickers,
        start=config.start,
        end=config.end,
        auto_adjust=True,
        progress=False,
        group_by="column",
    )

    if data.empty:
        raise RuntimeError("yfinance returned no data. Check tickers or date range.")

    if isinstance(data.columns, pd.MultiIndex):
        close = data["Close"]
    else:
        close = data["Close"].to_frame()

    close = close.reindex(columns=tickers)
    close.to_csv(cache_file)
    return close


def validate_prices(prices: pd.DataFrame) -> dict[str, float]:
    nan_pct = prices.isna().mean().to_dict()
    return {ticker: float(pct) for ticker, pct in nan_pct.items()}


if __name__ == "__main__":
    cfg = FetchConfig()
    df = fetch_prices(cfg)
    nan_pct = validate_prices(df)

    print(f"Rows: {len(df):,}")
    print(f"Columns: {len(df.columns)}")
    print(f"Date range: {df.index.min().date()} to {df.index.max().date()}")
    print("NaN % per ticker:")
    for ticker, pct in nan_pct.items():
        print(f"  {ticker}: {pct:.2%}")
