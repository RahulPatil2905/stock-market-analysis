import numpy as np
import pandas as pd


def calculate_advanced_indicators(data):
    """
    Add EMA, Bollinger Bands, ATR and Stochastic Oscillator columns.

    The input DataFrame must contain numeric Close, High and Low columns.
    A copy is returned; the caller's DataFrame is not modified.
    """
    required = ["Close", "High", "Low"]
    missing = [column for column in required if column not in data.columns]
    if missing:
        raise ValueError(
            "Missing required columns: " + ", ".join(missing)
        )

    if data.empty:
        raise ValueError("The stock data is empty.")

    result = data.copy()

    for column in required:
        result[column] = pd.to_numeric(result[column], errors="coerce")

    if result[required].isna().all(axis=None):
        raise ValueError("OHLC data does not contain usable numeric values.")

    close = result["Close"]
    high = result["High"]
    low = result["Low"]

    result["EMA12"] = close.ewm(span=12, adjust=False).mean()
    result["EMA26"] = close.ewm(span=26, adjust=False).mean()

    middle = close.rolling(window=20, min_periods=20).mean()
    standard_deviation = close.rolling(window=20, min_periods=20).std()

    result["Bollinger Middle"] = middle
    result["Bollinger Upper"] = middle + (2 * standard_deviation)
    result["Bollinger Lower"] = middle - (2 * standard_deviation)

    previous_close = close.shift(1)
    true_range = pd.concat(
        [
            high - low,
            (high - previous_close).abs(),
            (low - previous_close).abs()
        ],
        axis=1
    ).max(axis=1)

    result["ATR14"] = true_range.rolling(
        window=14,
        min_periods=14
    ).mean()

    lowest_low = low.rolling(window=14, min_periods=14).min()
    highest_high = high.rolling(window=14, min_periods=14).max()
    price_range = (highest_high - lowest_low).replace(0, np.nan)

    result["Stochastic %K"] = (
        (close - lowest_low) / price_range
    ) * 100

    result["Stochastic %D"] = result["Stochastic %K"].rolling(
        window=3,
        min_periods=3
    ).mean()

    return result
