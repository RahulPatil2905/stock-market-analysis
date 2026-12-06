import unittest

import numpy as np
import pandas as pd

from health_score import calculate_stock_health_score


class TestStockHealthScore(unittest.TestCase):
    def setUp(self):
        close = pd.Series(np.linspace(100, 150, 80))
        self.prices = pd.DataFrame({
            "Close": close,
            "MA20": close * 0.98,
            "MA50": close * 0.95,
            "RSI": 55.0,
            "MACD": 2.0,
            "Signal Line": 1.0,
            "Stochastic %K": 60.0,
            "Stochastic %D": 50.0,
        })
        self.fundamentals = {
            "Trailing P/E": 18,
            "Price to Book": 2,
            "Profit Margin": 0.12,
            "Return on Equity": 0.17,
            "Revenue Growth": 0.10,
            "Debt to Equity": 40,
            "Current Ratio": 1.8,
            "Quick Ratio": 1.2,
        }

    def test_returns_bounded_score_and_coverage(self):
        result = calculate_stock_health_score(self.prices, self.fundamentals)
        self.assertGreaterEqual(result["score"], 0)
        self.assertLessEqual(result["score"], 100)
        self.assertGreater(result["coverage_percent"], 0)
        self.assertEqual(len(result["components"]), 4)

    def test_missing_fundamental_values_are_not_scored_as_zero(self):
        result = calculate_stock_health_score(self.prices, {})
        fundamental = next(c for c in result["components"] if c["name"] == "Fundamental Strength")
        self.assertIsNone(fundamental["score"])
        self.assertEqual(fundamental["available_metrics"], 0)

    def test_invalid_price_data_is_rejected(self):
        with self.assertRaises(ValueError):
            calculate_stock_health_score(pd.DataFrame(), self.fundamentals)

    def test_missing_close_column_is_rejected(self):
        with self.assertRaises(ValueError):
            calculate_stock_health_score(pd.DataFrame({"Open": [1, 2]}), self.fundamentals)

    def test_non_finite_fundamental_values_are_ignored(self):
        report = dict(self.fundamentals)
        report["Trailing P/E"] = float("nan")
        result = calculate_stock_health_score(self.prices, report)
        fundamental = next(c for c in result["components"] if c["name"] == "Fundamental Strength")
        pe = next(m for m in fundamental["details"] if m["Metric"] == "Trailing P/E")
        self.assertIsNone(pe["Score"])

    def test_all_components_explain_their_metrics(self):
        result = calculate_stock_health_score(self.prices, self.fundamentals)
        for component in result["components"]:
            self.assertTrue(component["details"])
            self.assertTrue(all("Explanation" in metric for metric in component["details"]))


if __name__ == "__main__":
    unittest.main()
