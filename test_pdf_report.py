import unittest
from io import BytesIO

import pandas as pd
from pypdf import PdfReader

from pdf_report import create_stock_research_pdf


class PDFReportTests(unittest.TestCase):
    def test_generates_valid_pdf_with_minimal_data(self):
        pdf_bytes = create_stock_research_pdf("RELIANCE.NS", "1 Year")
        self.assertTrue(pdf_bytes.startswith(b"%PDF"))
        reader = PdfReader(BytesIO(pdf_bytes))
        self.assertGreaterEqual(len(reader.pages), 1)
        text = "\n".join(page.extract_text() or "" for page in reader.pages)
        self.assertIn("Stock Research Report", text)
        self.assertIn("Data Limitations and Disclaimer", text)

    def test_includes_supplied_price_and_fundamental_data(self):
        prices = pd.DataFrame({"Close": [100.0, 110.0, 120.0]})
        fundamentals = {
            "Company Name": "Example Company",
            "Sector": "Technology",
            "Trailing P/E": 25.4,
        }
        pdf_bytes = create_stock_research_pdf(
            "EXAMPLE.NS", "1 Year", prices=prices, fundamentals=fundamentals
        )
        text = "\n".join(page.extract_text() or "" for page in PdfReader(BytesIO(pdf_bytes)).pages)
        self.assertIn("Example Company", text)
        self.assertIn("120.00", text)
        self.assertIn("25.4", text)

    def test_missing_optional_sections_do_not_fail(self):
        pdf_bytes = create_stock_research_pdf(
            "EMPTY.NS", "6 Months",
            health_result=None,
            financial_trends=pd.DataFrame(),
        )
        self.assertTrue(pdf_bytes.startswith(b"%PDF"))


if __name__ == "__main__":
    unittest.main()
