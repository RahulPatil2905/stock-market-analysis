import unittest

import numpy as np
import pandas as pd

from indicators import calculate_indicators


class TestStockIndicators(unittest.TestCase):

    def setUp(self):

        dates = pd.date_range(
            start="2026-01-01",
            periods=60,
            freq="D"
        )

        self.data = pd.DataFrame(
            {
                "Close": np.arange(100, 160)
            },
            index=dates
        )

    def test_moving_average(self):

        result = calculate_indicators(
            self.data
        )

        self.assertAlmostEqual(
            result["MA20"].iloc[-1],
            149.5
        )

        self.assertAlmostEqual(
            result["MA50"].iloc[-1],
            134.5
        )

    def test_daily_returns(self):

        result = calculate_indicators(
            self.data
        )

        expected_return = (
            (101 - 100) / 100
        ) * 100

        self.assertAlmostEqual(
            result["Daily Return"].iloc[1],
            expected_return
        )

    def test_rsi(self):

        result = calculate_indicators(
            self.data
        )

        self.assertAlmostEqual(
            result["RSI"].iloc[-1],
            100
        )

    def test_macd(self):

        result = calculate_indicators(
            self.data
        )

        self.assertGreater(
            result["MACD"].iloc[-1],
            0
        )

    def test_drawdown(self):

        result = calculate_indicators(
            self.data
        )

        self.assertAlmostEqual(
            result["Drawdown"].iloc[-1],
            0
        )

    def test_missing_close_column(self):

        invalid_data = pd.DataFrame(
            {
                "Open": [100, 101, 102]
            }
        )

        with self.assertRaises(ValueError):

            calculate_indicators(
                invalid_data
            )

    def test_empty_data(self):

        empty_data = pd.DataFrame(
            {
                "Close": []
            }
        )

        with self.assertRaises(ValueError):

            calculate_indicators(
                empty_data
            )


if __name__ == "__main__":

    unittest.main()