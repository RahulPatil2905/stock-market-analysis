import unittest

import numpy as np
import pandas as pd

from advanced_indicators import calculate_advanced_indicators


class TestAdvancedIndicators(unittest.TestCase):

    def setUp(self):
        index = pd.date_range("2024-01-01", periods=60, freq="D")
        close = pd.Series(np.linspace(100, 130, 60), index=index)
        self.data = pd.DataFrame({
            "Close": close,
            "High": close + 2,
            "Low": close - 2,
            "Volume": 1000
        })

    def test_adds_expected_columns(self):
        result = calculate_advanced_indicators(self.data)
        expected = [
            "EMA12", "EMA26", "Bollinger Middle",
            "Bollinger Upper", "Bollinger Lower",
            "ATR14", "Stochastic %K", "Stochastic %D"
        ]
        for column in expected:
            self.assertIn(column, result.columns)

    def test_does_not_modify_original_dataframe(self):
        original_columns = list(self.data.columns)
        calculate_advanced_indicators(self.data)
        self.assertEqual(list(self.data.columns), original_columns)

    def test_ema_values_are_numeric(self):
        result = calculate_advanced_indicators(self.data)
        self.assertTrue(np.isfinite(result["EMA12"].iloc[-1]))
        self.assertTrue(np.isfinite(result["EMA26"].iloc[-1]))

    def test_bollinger_upper_above_lower(self):
        result = calculate_advanced_indicators(self.data)
        self.assertGreater(
            result["Bollinger Upper"].iloc[-1],
            result["Bollinger Lower"].iloc[-1]
        )

    def test_stochastic_is_between_zero_and_100(self):
        result = calculate_advanced_indicators(self.data)
        value = result["Stochastic %K"].iloc[-1]
        self.assertGreaterEqual(value, 0)
        self.assertLessEqual(value, 100)

    def test_missing_required_column_raises_error(self):
        with self.assertRaises(ValueError):
            calculate_advanced_indicators(self.data.drop(columns=["High"]))


if __name__ == "__main__":
    unittest.main()
