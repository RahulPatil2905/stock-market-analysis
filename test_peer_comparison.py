import unittest
from unittest.mock import patch
import sys
import types

# Keep unit tests runnable in minimal environments without Streamlit installed.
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

from peer_comparison import normalize_symbols, build_peer_comparison


class TestPeerComparison(unittest.TestCase):
    def test_normalize_deduplicates_and_uppercases(self):
        self.assertEqual(
            normalize_symbols(" reliance.ns, TCS.NS, reliance.ns "),
            ["RELIANCE.NS", "TCS.NS"],
        )

    def test_normalize_ignores_invalid_symbols(self):
        self.assertEqual(normalize_symbols(["TCS.NS", "bad symbol", ""]), ["TCS.NS"])

    def test_rejects_more_than_eight_symbols(self):
        with self.assertRaises(ValueError):
            normalize_symbols([f"STOCK{i}.NS" for i in range(9)])

    def test_requires_at_least_two_symbols(self):
        with self.assertRaises(ValueError):
            build_peer_comparison(["TCS.NS"])

    @patch("peer_comparison.fetch_fundamental_report")
    @patch("peer_comparison.download_stock_data")
    def test_builds_comparison_rows(self, mock_download, mock_fundamentals):
        close = pd.Series(np.linspace(100, 150, 80))
        prices = pd.DataFrame({
            "Close": close,
            "High": close + 2,
            "Low": close - 2,
            "Volume": 100000,
        })
        mock_download.return_value = prices
        mock_fundamentals.side_effect = [
            {"Company Name": "Tata Consultancy Services", "Sector": "Technology"},
            {"Company Name": "Infosys", "Sector": "Technology"},
        ]
        result, errors = build_peer_comparison(["TCS.NS", "INFY.NS"])
        self.assertEqual(len(result), 2)
        self.assertEqual(errors, [])
        self.assertIn("Health Score", result.columns)
        self.assertTrue(result["Health Score"].between(0, 100).all())
        self.assertTrue((result["Sector"] == "Technology").all())

    @patch("peer_comparison.fetch_fundamental_report")
    @patch("peer_comparison.download_stock_data")
    def test_one_provider_failure_does_not_stop_other_peers(self, mock_download, mock_fundamentals):
        close = pd.Series(np.linspace(100, 150, 80))
        prices = pd.DataFrame({
            "Close": close,
            "High": close + 2,
            "Low": close - 2,
            "Volume": 100000,
        })
        mock_download.side_effect = [RuntimeError("provider unavailable"), prices]
        mock_fundamentals.return_value = {"Company Name": "Infosys", "Sector": "Technology"}
        result, errors = build_peer_comparison(["BAD.NS", "INFY.NS"])
        self.assertEqual(len(result), 1)
        self.assertEqual(result.iloc[0]["Symbol"], "INFY.NS")
        self.assertEqual(errors[0]["Symbol"], "BAD.NS")


if __name__ == "__main__":
    unittest.main()
