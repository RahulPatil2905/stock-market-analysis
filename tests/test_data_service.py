import unittest
from unittest.mock import Mock, patch

import pandas as pd

import data_service


class TestStockDataService(unittest.TestCase):

    def setUp(self):
        data_service.download_stock_data.clear()

    def tearDown(self):
        data_service.download_stock_data.clear()

    @patch("data_service.yf.Ticker")
    def test_returns_valid_historical_data(self, ticker_mock):
        index = pd.date_range("2025-01-01", periods=3, freq="D")
        expected = pd.DataFrame({
            "Close": [100.0, 101.0, 102.0],
            "High": [102.0, 103.0, 104.0],
            "Low": [99.0, 100.0, 101.0],
            "Volume": [1000, 1100, 1200]
        }, index=index)
        ticker_mock.return_value.history.return_value = expected

        result = data_service.download_stock_data("TEST.NS", "1mo")

        self.assertEqual(len(result), 3)
        self.assertTrue({"Close", "High", "Low", "Volume"}.issubset(result.columns))

    @patch("data_service.yf.Ticker")
    def test_empty_provider_result_returns_empty_dataframe(self, ticker_mock):
        ticker_mock.return_value.history.return_value = pd.DataFrame()

        result = data_service.download_stock_data("EMPTY.NS", "1mo")

        self.assertTrue(result.empty)

    @patch("data_service.yf.Ticker")
    def test_missing_required_column_returns_empty_dataframe(self, ticker_mock):
        ticker_mock.return_value.history.return_value = pd.DataFrame({
            "Close": [100.0],
            "High": [101.0],
            "Low": [99.0]
        })

        result = data_service.download_stock_data("INCOMPLETE.NS", "1mo")

        self.assertTrue(result.empty)

    @patch("data_service.yf.Ticker")
    def test_provider_network_error_is_propagated_for_ui_handling(self, ticker_mock):
        ticker_mock.return_value.history.side_effect = ConnectionError("network unavailable")

        with self.assertRaises(ConnectionError):
            data_service.download_stock_data("TEST.NS", "1mo")


if __name__ == "__main__":
    unittest.main()
