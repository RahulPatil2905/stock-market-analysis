"""Watchlist intelligence metrics based on historical price data."""

import math
import re

import pandas as pd

from data_service import download_stock_data
from indicators import calculate_indicators

SYMBOL_PATTERN = re.compile(r"[A-Z0-9^=.-]{1,30}")


def normalize_watchlist_symbols(symbols):
    """Return unique, valid ticker symbols in their original order."""
    if symbols is None:
        return []
    if isinstance(symbols, str):
        symbols = symbols.split(",")

    result = []
    for item in symbols:
        symbol = str(item).strip().upper()
        if symbol and SYMBOL_PATTERN.fullmatch(symbol) and symbol not in result:
            result.append(symbol)
    return result


def _finite(value):
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None


def _percent_change(series, periods):
    clean = pd.to_numeric(series, errors="coerce").dropna()
    if len(clean) <= periods:
        return None
    previous = _finite(clean.iloc[-periods - 1])
    latest = _finite(clean.iloc[-1])
    if previous in (None, 0) or latest is None:
        return None
    return (latest / previous - 1) * 100


def build_watchlist_intelligence(symbols, period="1y"):
    """Fetch each watchlist symbol independently and calculate summary metrics.

    Failed symbols are returned separately so one provider error cannot stop
    the rest of the watchlist from being analysed.
    """
    symbols = normalize_watchlist_symbols(symbols)
    rows = []
    errors = []

    for symbol in symbols:
        try:
            prices = download_stock_data(symbol, period)
            if prices is None or prices.empty or "Close" not in prices.columns:
                raise ValueError("No historical price data was returned.")

            prices = calculate_indicators(prices.copy())
            close = pd.to_numeric(prices["Close"], errors="coerce").dropna()
            if len(close) < 2:
                raise ValueError("Not enough valid closing prices.")

            latest = _finite(close.iloc[-1])
            previous = _finite(close.iloc[-2])
            if latest is None or previous in (None, 0):
                raise ValueError("Latest closing price is invalid.")

            daily_change = latest - previous
            daily_change_pct = (daily_change / previous) * 100
            one_month_return = _percent_change(close, 21)

            rsi = _finite(prices["RSI"].iloc[-1]) if "RSI" in prices else None
            ma20 = _finite(prices["MA20"].iloc[-1]) if "MA20" in prices else None
            ma50 = _finite(prices["MA50"].iloc[-1]) if "MA50" in prices else None

            if ma20 is None or ma50 is None:
                trend = "Insufficient history"
            elif latest > ma20 and ma20 > ma50:
                trend = "Positive"
            elif latest < ma20 and ma20 < ma50:
                trend = "Negative"
            else:
                trend = "Mixed"

            returns = close.pct_change().replace([float("inf"), -float("inf")], float("nan")).dropna()
            volatility = (
                _finite(returns.std() * math.sqrt(252) * 100)
                if len(returns) >= 2 else None
            )
            running_peak = close.cummax()
            drawdown = (close / running_peak - 1) * 100
            max_drawdown = _finite(drawdown.min())

            rows.append({
                "Symbol": symbol,
                "Latest Close": latest,
                "Daily Change": daily_change,
                "Daily Change (%)": daily_change_pct,
                "1-Month Return (%)": one_month_return,
                "RSI (14)": rsi,
                "Trend": trend,
                "Annualized Volatility (%)": volatility,
                "Maximum Drawdown (%)": max_drawdown,
            })
        except Exception as error:
            errors.append({"Symbol": symbol, "Error": str(error)})

    return pd.DataFrame(rows), errors
