"""Utilities for discovering currently listed NSE equity symbols.

The official NSE equity master is the primary source. A small fallback list
keeps the stock picker usable if the exchange website is temporarily blocked.
"""
from pathlib import Path
import io

import pandas as pd
import requests

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
CACHE_FILE = DATA_DIR / "nse_equities.csv"
NSE_EQUITY_URL = "https://nsearchives.nseindia.com/content/equities/EQUITY_L.csv"

FALLBACK_STOCKS = [
    ("RELIANCE", "Reliance Industries Limited"),
    ("TCS", "Tata Consultancy Services Limited"),
    ("HDFCBANK", "HDFC Bank Limited"),
    ("ICICIBANK", "ICICI Bank Limited"),
    ("INFY", "Infosys Limited"),
    ("ITC", "ITC Limited"),
    ("SBIN", "State Bank of India"),
    ("BHARTIARTL", "Bharti Airtel Limited"),
    ("LT", "Larsen & Toubro Limited"),
    ("TATAMOTORS", "Tata Motors Limited"),
]


def _normalize_equity_list(frame):
    """Normalize an NSE equity master DataFrame to Symbol/Company columns."""
    if frame is None or frame.empty:
        return pd.DataFrame(columns=["Symbol", "Company", "Yahoo Symbol"])

    frame = frame.copy()
    frame.columns = [str(column).strip().upper() for column in frame.columns]
    symbol_col = next((c for c in ("SYMBOL",) if c in frame.columns), None)
    company_col = next(
        (c for c in ("NAME OF COMPANY", "COMPANY NAME", "COMPANY", "NAME") if c in frame.columns),
        None,
    )
    series_col = " SERIES" if " SERIES" in frame.columns else "SERIES"

    if symbol_col is None:
        raise ValueError("The NSE file does not contain a SYMBOL column.")

    result = pd.DataFrame()
    result["Symbol"] = frame[symbol_col].astype(str).str.strip().str.upper()
    result["Company"] = (
        frame[company_col].astype(str).str.strip()
        if company_col else result["Symbol"]
    )

    # Keep ordinary equity series; exclude ETFs, debt, warrants and other instruments.
    if series_col in frame.columns:
        series = frame[series_col].astype(str).str.strip().str.upper()
        result = result[series.isin(["EQ", "BE", "BZ", "SM", "ST", "SZ"])].copy()

    result = result[result["Symbol"].str.fullmatch(r"[A-Z0-9&_-]+", na=False)]
    result = result.drop_duplicates(subset=["Symbol"]).sort_values("Symbol")
    result["Yahoo Symbol"] = result["Symbol"] + ".NS"
    return result.reset_index(drop=True)


def get_nse_equities():
    """Fetch the NSE equity master, falling back to last-known-good/local symbols."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if CACHE_FILE.exists():
        try:
            age_seconds = pd.Timestamp.now().timestamp() - CACHE_FILE.stat().st_mtime
            if age_seconds < 86400:
                cached = pd.read_csv(CACHE_FILE)
                cached = _normalize_equity_list(cached)
                if not cached.empty:
                    return cached, "Saved NSE list (refreshed within 24 hours)"
        except (OSError, ValueError, pd.errors.ParserError):
            pass

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36",
        "Accept": "text/csv,*/*",
        "Referer": "https://www.nseindia.com/",
    }

    try:
        response = requests.get(NSE_EQUITY_URL, headers=headers, timeout=20)
        response.raise_for_status()
        equities = _normalize_equity_list(pd.read_csv(io.BytesIO(response.content)))
        if equities.empty:
            raise ValueError("The NSE equity list was empty after filtering.")
        equities.to_csv(CACHE_FILE, index=False)
        return equities, "Live NSE equity master"
    except (requests.RequestException, ValueError, pd.errors.ParserError, OSError):
        if CACHE_FILE.exists():
            try:
                cached = pd.read_csv(CACHE_FILE)
                cached = _normalize_equity_list(cached)
                if not cached.empty:
                    return cached, "Saved NSE list (offline fallback)"
            except (OSError, ValueError, pd.errors.ParserError):
                pass

        fallback = pd.DataFrame(FALLBACK_STOCKS, columns=["Symbol", "Company"])
        fallback["Yahoo Symbol"] = fallback["Symbol"] + ".NS"
        return fallback, "Small built-in fallback list (NSE unavailable)"
