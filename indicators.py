import pandas as pd
import numpy as np


def calculate_indicators(data):

    data = data.copy()

    if "Close" not in data.columns:
        raise ValueError(
            "The DataFrame must contain a Close column."
        )

    close = data["Close"]

    if close.empty:
        raise ValueError(
            "The stock data is empty."
        )

    if not pd.api.types.is_numeric_dtype(close):
        raise ValueError(
            "The Close column must contain numeric values."
        )

    # Moving averages

    data["MA20"] = close.rolling(
        window=20,
        min_periods=20
    ).mean()

    data["MA50"] = close.rolling(
        window=50,
        min_periods=50
    ).mean()

    # Daily returns

    data["Daily Return"] = close.pct_change() * 100

    # RSI calculation

    delta = close.diff()

    gain = delta.clip(lower=0)

    loss = -delta.clip(upper=0)

    average_gain = gain.rolling(
        window=14,
        min_periods=14
    ).mean()

    average_loss = loss.rolling(
        window=14,
        min_periods=14
    ).mean()

    relative_strength = average_gain / average_loss.replace(
        0,
        np.nan
    )

    data["RSI"] = 100 - (
        100 / (1 + relative_strength)
    )

    # Handle special RSI cases

    data.loc[
        (average_loss == 0) & (average_gain > 0),
        "RSI"
    ] = 100

    data.loc[
        (average_loss == 0) & (average_gain == 0),
        "RSI"
    ] = 50

    # MACD calculation

    ema12 = close.ewm(
        span=12,
        adjust=False
    ).mean()

    ema26 = close.ewm(
        span=26,
        adjust=False
    ).mean()

    data["MACD"] = ema12 - ema26

    data["Signal Line"] = data["MACD"].ewm(
        span=9,
        adjust=False
    ).mean()

    data["MACD Histogram"] = (
        data["MACD"] - data["Signal Line"]
    )

    # Maximum drawdown

    running_max = close.cummax()

    data["Drawdown"] = (
        (close / running_max) - 1
    ) * 100

    return data