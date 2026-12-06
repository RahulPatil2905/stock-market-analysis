import unittest
from unittest.mock import patch, Mock

from fundamental_service import build_fundamental_report, fetch_fundamental_report


class TestFundamentalService(unittest.TestCase):

    def test_maps_provider_fields_to_display_labels(self):
        report = build_fundamental_report({
            "longName": "Example Limited",
            "trailingPE": 22.5,
            "sector": "Technology"
        })
        self.assertEqual(report["Company Name"], "Example Limited")
        self.assertEqual(report["Trailing P/E"], 22.5)
        self.assertEqual(report["Sector"], "Technology")

    def test_missing_fields_are_none(self):
        report = build_fundamental_report({"longName": "Example Limited"})
        self.assertIsNone(report["Forward P/E"])
        self.assertIsNone(report["Return on Equity"])

    def test_non_dictionary_input_raises_error(self):
        with self.assertRaises(ValueError):
            build_fundamental_report(None)

    def test_nan_values_are_ignored(self):
        report = build_fundamental_report({"trailingPE": float("nan")})
        self.assertIsNone(report["Trailing P/E"])

    @patch("fundamental_service.importlib.import_module")
    def test_fetches_and_maps_fundamental_info(self, import_mock):
        yf_mock = Mock()
        import_mock.return_value = yf_mock
        yf_mock.Ticker.return_value.get_info.return_value = {
            "longName": "Example Limited",
            "marketCap": 123456
        }
        fetch_fundamental_report.cache_clear()
        report = fetch_fundamental_report("EXAMPLE.NS")
        self.assertEqual(report["Company Name"], "Example Limited")
        self.assertEqual(report["Market Capitalization"], 123456)
        yf_mock.Ticker.assert_called_once_with("EXAMPLE.NS")
        fetch_fundamental_report.cache_clear()

    @patch("fundamental_service.importlib.import_module")
    def test_empty_provider_response_raises_error(self, import_mock):
        yf_mock = Mock()
        import_mock.return_value = yf_mock
        yf_mock.Ticker.return_value.get_info.return_value = {}
        fetch_fundamental_report.cache_clear()
        with self.assertRaises(ValueError):
            fetch_fundamental_report("NOINFO.NS")
        fetch_fundamental_report.cache_clear()


if __name__ == "__main__":
    unittest.main()
