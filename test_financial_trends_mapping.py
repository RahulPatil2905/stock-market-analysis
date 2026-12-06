import unittest
import pandas as pd

from financial_trends import build_financial_trends


class FinancialTrendMappingTests(unittest.TestCase):
    def test_compact_yahoo_labels_are_mapped(self):
        periods = [pd.Timestamp("2025-03-31"), pd.Timestamp("2024-03-31")]
        income = pd.DataFrame(
            [
                [1000, 800],
                [200, 160],
                [120, 96],
            ],
            index=["TotalRevenue", "OperatingIncome", "NetIncome"],
            columns=periods,
        )
        result = build_financial_trends(income, pd.DataFrame(), pd.DataFrame())
        latest = result[result["Fiscal Year"] == "2025"].iloc[0]
        self.assertEqual(latest["Revenue"], 1000)
        self.assertEqual(latest["Operating Income"], 200)
        self.assertEqual(latest["Net Income"], 120)
        self.assertAlmostEqual(latest["Operating Margin (%)"], 20.0)
        self.assertAlmostEqual(latest["Net Profit Margin (%)"], 12.0)

    def test_human_readable_labels_still_work(self):
        periods = [pd.Timestamp("2025-03-31")]
        income = pd.DataFrame(
            [[500], [75]], index=["Total Revenue", "Net Income"], columns=periods
        )
        result = build_financial_trends(income, pd.DataFrame(), pd.DataFrame())
        self.assertEqual(result.iloc[0]["Revenue"], 500)
        self.assertEqual(result.iloc[0]["Net Income"], 75)

    def test_revenue_growth_is_calculated(self):
        periods = [pd.Timestamp("2025-03-31"), pd.Timestamp("2024-03-31")]
        income = pd.DataFrame(
            [[1200, 1000], [120, 100]],
            index=["TotalRevenue", "NetIncome"],
            columns=periods,
        )
        result = build_financial_trends(income, pd.DataFrame(), pd.DataFrame())
        latest = result[result["Fiscal Year"] == "2025"].iloc[0]
        self.assertAlmostEqual(latest["Revenue Growth (%)"], 20.0)
        self.assertAlmostEqual(latest["Net Income Growth (%)"], 20.0)

    def test_cash_flow_and_capex_calculate_free_cash_flow(self):
        periods = [pd.Timestamp("2025-03-31")]
        cash_flow = pd.DataFrame(
            [[300], [-80]],
            index=["OperatingCashFlow", "CapitalExpenditure"],
            columns=periods,
        )
        result = build_financial_trends(pd.DataFrame(), pd.DataFrame(), cash_flow)
        self.assertEqual(result.iloc[0]["Operating Cash Flow"], 300)
        self.assertEqual(result.iloc[0]["Free Cash Flow"], 220)

    def test_missing_fields_remain_missing(self):
        periods = [pd.Timestamp("2025-03-31")]
        income = pd.DataFrame([[50]], index=["OperatingIncome"], columns=periods)
        result = build_financial_trends(income, pd.DataFrame(), pd.DataFrame())
        self.assertTrue(pd.isna(result.iloc[0]["Revenue"]))
        self.assertTrue(pd.isna(result.iloc[0]["Net Income"]))

    def test_empty_statements_raise_clear_error(self):
        with self.assertRaises(ValueError):
            build_financial_trends(pd.DataFrame(), pd.DataFrame(), pd.DataFrame())


if __name__ == "__main__":
    unittest.main()
