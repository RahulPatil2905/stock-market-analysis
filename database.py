from contextlib import contextmanager
import sqlite3
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = DATA_DIR / "stock_analysis.db"


@contextmanager
def get_connection():
    """Open, manage and always close a SQLite database connection."""

    conn = sqlite3.connect(DB_PATH)

    try:
        with conn:
            yield conn
    finally:
        conn.close()

def initialize_database():
    """Create the application tables if they do not already exist."""
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS analysis_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                symbol TEXT,
                latest_price REAL,
                daily_change REAL,
                daily_return REAL,
                volatility REAL,
                analysis_date TEXT
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS watchlist (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                symbol TEXT UNIQUE,
                added_date TEXT
            )
        """)


def save_analysis(symbol, data):
    """Calculate summary metrics and save one analysis record."""
    if data is None or data.empty or "Close" not in data.columns:
        raise ValueError("Cannot save analysis: valid closing-price data is required.")

    close = pd.to_numeric(data["Close"], errors="coerce").dropna()
    if close.empty:
        raise ValueError("Cannot save analysis: no valid closing prices were found.")

    latest_price = float(close.iloc[-1])
    daily_change = 0.0
    daily_return = 0.0

    if len(close) >= 2:
        previous_price = float(close.iloc[-2])
        if previous_price != 0:
            daily_change = latest_price - previous_price
            daily_return = (daily_change / previous_price) * 100

    returns = close.pct_change().dropna()
    volatility = 0.0

    if len(returns) >= 2:
        volatility = float(returns.std() * np.sqrt(252) * 100)

    with get_connection() as conn:
        conn.execute("""
            INSERT INTO analysis_history (
                symbol,
                latest_price,
                daily_change,
                daily_return,
                volatility,
                analysis_date
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            symbol,
            latest_price,
            daily_change,
            daily_return,
            volatility,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))


def add_to_watchlist(symbol):
    with get_connection() as conn:
        conn.execute("""
            INSERT OR IGNORE INTO watchlist (symbol, added_date)
            VALUES (?, ?)
        """, (
            symbol,
            datetime.now().strftime("%Y-%m-%d")
        ))


def remove_from_watchlist(symbol):
    with get_connection() as conn:
        conn.execute(
            "DELETE FROM watchlist WHERE symbol = ?",
            (symbol,)
        )


def get_watchlist():
    with get_connection() as conn:
        return pd.read_sql_query(
            "SELECT * FROM watchlist ORDER BY added_date DESC",
            conn
        )


def get_analysis_history():
    with get_connection() as conn:
        return pd.read_sql_query("""
            SELECT *
            FROM analysis_history
            ORDER BY id DESC
            LIMIT 100
        """, conn)
