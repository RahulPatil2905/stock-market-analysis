import pandas as pd
import streamlit as st
import yfinance as yf


@st.cache_data(ttl=900, show_spinner=False)
def download_stock_data(symbol, period):
    """
    Download and validate historical stock data.

    Returns an empty DataFrame when the provider returns no usable data.
    Network/provider exceptions are allowed to reach the calling UI,
    where the application already displays a helpful error message.
    """
    ticker = yf.Ticker(symbol)

    data = ticker.history(
        period=period,
        auto_adjust=True
    )

    if data is None or data.empty:
        return pd.DataFrame()

    data = data.copy()
    data = data.sort_index()
    data = data[~data.index.duplicated(keep="last")]

    required_columns = ["Close", "High", "Low", "Volume"]

    for column in required_columns:
        if column not in data.columns:
            return pd.DataFrame()

    data = data.dropna(subset=["Close"])

    if data.empty:
        return pd.DataFrame()

    return data
