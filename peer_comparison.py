"""Peer comparison service for the Stock Market Analysis application."""

import math
import re

import pandas as pd

from advanced_indicators import calculate_advanced_indicators
from data_service import download_stock_data
from fundamental_service import fetch_fundamental_report
from health_score import calculate_stock_health_score
from indicators import calculate_indicators

SYMBOL_PATTERN = re.compile(r"[A-Z0-9^=.-]{1,30}")


def normalize_symbols(symbols, maximum=8):
    """Validate, uppercase and de-duplicate a sequence of Yahoo symbols."""
    if isinstance(symbols, str):
        symbols = symbols.split(",")

    normalized = []
    for raw_symbol in symbols or []:
        symbol = str(raw_symbol).strip().upper()
        if not symbol or not SYMBOL_PATTERN.fullmatch(symbol):
            continue
        if symbol not in normalized:
            normalized.append(symbol)

    if len(normalized) > maximum:
        raise ValueError(f"Please compare no more than {maximum} stocks at a time.")
    return normalized


def _finite_number(value):
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None


def build_peer_comparison(symbols, period="1y"):
    """Build comparable health and fundamental metrics for valid symbols.

    Each symbol is processed independently. A provider failure for one symbol
    is returned in `errors` and does not prevent the remaining peers loading.
    """
    symbols = normalize_symbols(symbols)
    if len(symbols) < 2:
        raise ValueError("Enter at least two valid stock symbols to compare.")

    rows = []
    errors = []

    for symbol in symbols:
        try:
            prices = download_stock_data(symbol, period)
            if prices is None or prices.empty:
                raise ValueError("No historical price data was returned.")

            prices = calculate_indicators(prices)
            prices = calculate_advanced_indicators(prices)
            fundamentals = fetch_fundamental_report(symbol)
            health = calculate_stock_health_score(prices, fundamentals)

            close = pd.to_numeric(prices["Close"], errors="coerce").dropna()
            returns = close.pct_change().replace([float("inf"), -float("inf")], float("nan")).dropna()
            volatility = (
                _finite_number(returns.std() * (252 ** 0.5) * 100)
                if len(returns) >= 2 else None
            )

            component_scores = {
                item["name"]: item["score"] for item in health["components"]
            }
            rows.append({
                "Symbol": symbol,
                "Company": fundamentals.get("Company Name") or symbol,
                "Sector": fundamentals.get("Sector") or "Not available",
                "Industry": fundamentals.get("Industry") or "Not available",
                "Latest Close": _finite_number(close.iloc[-1]) if not close.empty else None,
                "Health Score": health["score"],
                "Assessment": health["label"],
                "Coverage (%)": health["coverage_percent"],
                "Technical Score": component_scores.get("Technical Strength"),
                "Fundamental Score": component_scores.get("Fundamental Strength"),
                "Financial Health Score": component_scores.get("Financial Health"),
                "Historical Risk Score": component_scores.get("Historical Risk"),
                "Trailing P/E": _finite_number(fundamentals.get("Trailing P/E")),
                "ROE": _finite_number(fundamentals.get("Return on Equity")),
                "Revenue Growth": _finite_number(fundamentals.get("Revenue Growth")),
                "Debt to Equity": _finite_number(fundamentals.get("Debt to Equity")),
                "Annualized Volatility (%)": volatility,
            })
        except Exception as error:
            errors.append({"Symbol": symbol, "Error": str(error)})

    comparison = pd.DataFrame(rows)
    if not comparison.empty:
        comparison = comparison.sort_values(
            "Health Score", ascending=False, kind="stable"
        ).reset_index(drop=True)
    return comparison, errors
