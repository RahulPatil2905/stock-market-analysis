import sys
import types
import unittest
from unittest.mock import patch

try:
    import yfinance  # noqa: F401
except ImportError:
    stub = types.ModuleType("yfinance")
    stub.Ticker = lambda symbol: None
    sys.modules["yfinance"] = stub

import pandas as pd

from financial_trends import build_financial_trends, fetch_financial_trends


class TestFinancialTrends(unittest.TestCase):
    def setUp(self):
        self.income = pd.DataFrame(
            {
                pd.Timestamp("2023-03-31"): [1000, 200, 100, 80],
                pd.Timestamp("2024-03-31"): [1200, 300, 150, 120],
            },
            index=["Total Revenue", "Operating Income", "Net Income", "Gross Profit"],
        )
        self.balance = pd.DataFrame(
            {
                pd.Timestamp("2023-03-31"): [400, 800, 1500],
                pd.Timestamp("2024-03-31"): [450, 900, 1700],
            },
            index=["Total Debt", "Stockholders Equity", "Total Assets"],
        )
        self.cash = pd.DataFrame(
            {
                pd.Timestamp("2023-03-31"): [180, 130],
                pd.Timestamp("2024-03-31"): [220, 170],
            },
            index=["Operating Cash Flow", "Free Cash Flow"],
        )

    def test_builds_chronological_annual_rows(self):
        result = build_financial_trends(self.income, self.balance, self.cash)
        self.assertEqual(result["Fiscal Year"].tolist(), ["2023", "2024"])

    def test_calculates_revenue_growth(self):
        result = build_financial_trends(self.income, self.balance, self.cash)
        self.assertAlmostEqual(result.loc[1, "Revenue Growth (%)"], 20.0)

    def test_calculates_net_income_growth(self):
        result = build_financial_trends(self.income, self.balance, self.cash)
        self.assertAlmostEqual(result.loc[1, "Net Income Growth (%)"], 50.0)

    def test_calculates_margins_and_debt_equity(self):
        result = build_financial_trends(self.income, self.balance, self.cash)
        self.assertAlmostEqual(result.loc[1, "Operating Margin (%)"], 25.0)
        self.assertAlmostEqual(result.loc[1, "Net Profit Margin (%)"], 12.5)
        self.assertAlmostEqual(result.loc[1, "Debt / Equity"], 0.5)

    def test_missing_statement_values_remain_missing(self):
        result = build_financial_trends(self.income, pd.DataFrame(), pd.DataFrame())
        self.assertTrue(pd.isna(result.loc[0, "Debt / Equity"]))

    def test_rejects_all_empty_statements(self):
        with self.assertRaises(ValueError):
            build_financial_trends(pd.DataFrame(), pd.DataFrame(), pd.DataFrame())

    @patch("financial_trends.importlib.import_module")
    def test_fetch_uses_yfinance_annual_statement_methods(self, mock_import):
        ticker = types.SimpleNamespace(
            get_income_stmt=lambda freq="yearly": self.income,
            get_balance_sheet=lambda freq="yearly": self.balance,
            get_cash_flow=lambda freq="yearly": self.cash,
        )
        mock_import.return_value = types.SimpleNamespace(Ticker=lambda symbol: ticker)
        fetch_financial_trends.cache_clear()
        result = fetch_financial_trends("TEST.NS")
        self.assertEqual(len(result), 2)
        fetch_financial_trends.cache_clear()


if __name__ == "__main__":
    unittest.main()
