# Stock Market Analysis

A Python-based stock market analysis application developed using Streamlit. The application provides tools to analyze stock market data, compare stocks, examine company fundamentals, monitor watchlists, and explore technical indicators.

## Features

- **Dashboard:** Overview of stock market information.
- **Stock Analysis:** Analyze individual stocks using historical market data.
- **Stock Comparison:** Compare multiple stocks using charts and data tables.
- **Fundamental Analysis:** Examine company fundamentals and financial metrics.
- **Watchlist:** Maintain and monitor selected stocks.
- **Financial Trends:** Analyze financial performance and trends.
- **Technical Indicators:** Explore technical indicators for stock analysis.
- **PDF Reports:** Generate downloadable stock analysis reports.

## Technologies Used

- Python
- Streamlit
- Pandas
- NumPy
- Plotly
- yfinance
- SQLite
- ReportLab
- pypdf

## Project Structure

```text
Stock_Market_Analysis/
|-- app.py
|-- advanced_indicators.py
|-- database.py
|-- data_service.py
|-- financial_trends.py
|-- fundamental_service.py
|-- health_score.py
|-- indicators.py
|-- pdf_report.py
|-- peer_comparison.py
|-- stock_universe.py
|-- watchlist_intelligence.py
|-- data/
|   |-- nse_equities.csv
|   |-- stock_analysis.db
|-- tests/
|-- requirements.txt
|-- .gitignore
|-- README.md
```

## Installation

1. Clone the repository:

   ```bash
   git clone https://github.com/RahulPatil2905/stock-market-analysis.git
   ```

2. Navigate to the project directory:

   ```bash
   cd stock-market-analysis
   ```

3. Create a virtual environment:

   ```bash
   python -m venv .venv
   ```

4. Activate the environment on Windows:

   ```powershell
   .venv\Scripts\Activate.ps1
   ```

5. Install dependencies:

   ```bash
   python -m pip install -r requirements.txt
   ```

## Run the Application

```bash
streamlit run app.py
```

Open the local URL displayed in the terminal, usually:

http://localhost:8501

## Run Tests

```bash
python -m pytest -v --ignore=test_results.txt
```

## Data Sources

Historical stock market data is retrieved using yfinance. The project also includes an NSE equities dataset and an SQLite database for application data.

## Disclaimer

This application is intended for educational and analytical purposes only. It does not provide financial advice or guarantee investment returns.