from functools import lru_cache
import importlib


# Maps display labels to Yahoo Finance info fields.
FIELD_MAP = {
    "Company Name": "longName",
    "Sector": "sector",
    "Industry": "industry",
    "Exchange": "exchange",
    "Currency": "currency",
    "Business Summary": "longBusinessSummary",
    "Market Capitalization": "marketCap",
    "Enterprise Value": "enterpriseValue",
    "Trailing P/E": "trailingPE",
    "Forward P/E": "forwardPE",
    "Price to Book": "priceToBook",
    "Price to Sales": "priceToSalesTrailing12Months",
    "PEG Ratio": "pegRatio",
    "Enterprise Value / EBITDA": "enterpriseToEbitda",
    "Profit Margin": "profitMargins",
    "Operating Margin": "operatingMargins",
    "Gross Margin": "grossMargins",
    "Return on Equity": "returnOnEquity",
    "Return on Assets": "returnOnAssets",
    "Debt to Equity": "debtToEquity",
    "Current Ratio": "currentRatio",
    "Quick Ratio": "quickRatio",
    "Revenue Growth": "revenueGrowth",
    "Earnings Growth": "earningsGrowth",
    "Dividend Yield": "dividendYield",
    "Beta": "beta",
    "52-Week High": "fiftyTwoWeekHigh",
    "52-Week Low": "fiftyTwoWeekLow",
}


def build_fundamental_report(info):
    """Convert a provider info dictionary into stable display labels."""
    if not isinstance(info, dict):
        raise ValueError("Fundamental data must be provided as a dictionary.")

    report = {}
    for label, source_key in FIELD_MAP.items():
        value = info.get(source_key)
        # Ignore NaN and infinite numeric values rather than displaying them.
        if isinstance(value, (int, float)):
            try:
                if value != value or value in (float("inf"), float("-inf")):
                    value = None
            except TypeError:
                value = None
        if value == "":
            value = None
        report[label] = value

    return report


@lru_cache(maxsize=64)
def fetch_fundamental_report(symbol):
    """
    Retrieve a cached fundamental snapshot using Yahoo Finance.

    Provider/network errors are raised to the Streamlit UI, which handles
    them and shows a user-friendly message. Missing individual fields
    remain None and do not prevent the rest of the report from displaying.
    """
    normalized_symbol = symbol.strip().upper()
    if not normalized_symbol:
        raise ValueError("A stock symbol is required.")

    try:
        yf = importlib.import_module("yfinance")
    except ImportError as error:
        raise RuntimeError(
            "yfinance is not installed. Install it with: pip install yfinance"
        ) from error

    ticker = yf.Ticker(normalized_symbol)
    info = ticker.get_info()
    if not isinstance(info, dict) or not info:
        raise ValueError(
            f"No fundamental information was returned for {normalized_symbol}."
        )

    return build_fundamental_report(info)
