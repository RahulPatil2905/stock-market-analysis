import unittest
from unittest.mock import patch
import sys
import types

# Allow unit tests to run without Streamlit or yfinance installed.
try:
    import streamlit  # noqa: F401
except ImportError:
    streamlit_stub = types.ModuleType("streamlit")
    streamlit_stub.cache_data = lambda **kwargs: (lambda function: function)
    sys.modules["streamlit"] = streamlit_stub

try:
    import yfinance  # noqa: F401
except ImportError:
    yfinance_stub = types.ModuleType("yfinance")
    yfinance_stub.Ticker = lambda symbol: None
    sys.modules["yfinance"] = yfinance_stub

import numpy as np
import pandas as pd

from watchlist_intelligence import (
    normalize_watchlist_symbols,
    build_watchlist_intelligence,
)


class WatchlistIntelligenceTests(unittest.TestCase):
    def test_normalizes_and_deduplicates_symbols(self):
        self.assertEqual(
            normalize_watchlist_symbols(" reliance.ns, TCS.NS, reliance.ns, bad symbol "),
            ["RELIANCE.NS", "TCS.NS"],
        )

    def test_empty_symbols_returns_empty_list(self):
        self.assertEqual(normalize_watchlist_symbols([]), [])

    @patch("watchlist_intelligence.download_stock_data")
    def test_builds_watchlist_metrics(self, mock_download):
        close = pd.Series(np.linspace(100, 150, 100))
        prices = pd.DataFrame({
            "Close": close,
            "High": close + 2,
            "Low": close - 2,
            "Volume": 100000,
        })
        mock_download.return_value = prices

        result, errors = build_watchlist_intelligence(["TCS.NS"])
        self.assertEqual(len(result), 1)
        self.assertEqual(errors, [])
        self.assertAlmostEqual(result.iloc[0]["Latest Close"], 150)
        self.assertIn(result.iloc[0]["Trend"], ["Positive", "Negative", "Mixed", "Insufficient history"])
        self.assertIn("Maximum Drawdown (%)", result.columns)

    @patch("watchlist_intelligence.download_stock_data")
    def test_one_failure_does_not_stop_other_symbols(self, mock_download):
        close = pd.Series(np.linspace(100, 150, 100))
        prices = pd.DataFrame({
            "Close": close,
            "High": close + 2,
            "Low": close - 2,
            "Volume": 100000,
        })
        mock_download.side_effect = [RuntimeError("provider unavailable"), prices]

        result, errors = build_watchlist_intelligence(["BAD.NS", "INFY.NS"])
        self.assertEqual(result["Symbol"].tolist(), ["INFY.NS"])
        self.assertEqual(errors[0]["Symbol"], "BAD.NS")

    @patch("watchlist_intelligence.download_stock_data")
    def test_empty_price_data_is_reported_as_error(self, mock_download):
        mock_download.return_value = pd.DataFrame()
        result, errors = build_watchlist_intelligence(["EMPTY.NS"])
        self.assertTrue(result.empty)
        self.assertEqual(errors[0]["Symbol"], "EMPTY.NS")


if __name__ == "__main__":
    unittest.main()
