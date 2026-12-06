import unittest
import pandas as pd

from stock_universe import _normalize_equity_list


class TestStockUniverse(unittest.TestCase):
    def test_normalizes_nse_equity_rows(self):
        source = pd.DataFrame({
            "SYMBOL": ["RELIANCE", "TCS", "GOLDETF"],
            "NAME OF COMPANY": ["Reliance Industries", "Tata Consultancy Services", "Gold ETF"],
            " SERIES": ["EQ", "EQ", "EQ"],
        })
        result = _normalize_equity_list(source)
        self.assertEqual(result["Yahoo Symbol"].tolist(), ["GOLDETF.NS", "RELIANCE.NS", "TCS.NS"])
        self.assertEqual(result.loc[result["Symbol"] == "RELIANCE", "Company"].iloc[0], "Reliance Industries")

    def test_filters_non_equity_series(self):
        source = pd.DataFrame({
            "SYMBOL": ["ABC", "XYZ"],
            "NAME OF COMPANY": ["ABC Limited", "XYZ Limited"],
            " SERIES": ["EQ", "N1"],
        })
        result = _normalize_equity_list(source)
        self.assertEqual(result["Symbol"].tolist(), ["ABC"])

    def test_missing_symbol_column_raises(self):
        with self.assertRaises(ValueError):
            _normalize_equity_list(pd.DataFrame({"NAME OF COMPANY": ["Example"]}))


if __name__ == "__main__":
    unittest.main()
