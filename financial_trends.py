"""Annual financial trend analysis using Yahoo Finance statement data.

Handles both human-readable and compact Yahoo Finance row labels
(e.g. "Total Revenue" and "TotalRevenue").
"""

from functools import lru_cache
import importlib
import math
import re

import pandas as pd


STATEMENT_FIELDS = {
    "Revenue": (
        "Total Revenue", "Operating Revenue", "Revenue",
        "TotalRevenue", "OperatingRevenue",
    ),
    "Gross Profit": ("Gross Profit", "GrossProfit"),
    "Operating Income": ("Operating Income", "OperatingIncome", "EBIT"),
    "Net Income": (
        "Net Income", "Net Income Common Stockholders",
        "NetIncome", "NetIncomeCommonStockholders",
        "NetIncomeFromContinuingOperations",
    ),
    "Total Debt": (
        "Total Debt", "TotalDebt",
        "Long Term Debt And Capital Lease Obligation",
        "LongTermDebtAndCapitalLeaseObligation",
        "Long Term Debt", "LongTermDebt",
    ),
    "Total Equity": (
        "Stockholders Equity", "StockholdersEquity",
        "Total Stockholder Equity", "TotalStockholderEquity",
        "Total Equity Gross Minority Interest",
        "TotalEquityGrossMinorityInterest",
        "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest",
    ),
    "Total Assets": ("Total Assets", "TotalAssets"),
    "Operating Cash Flow": (
        "Operating Cash Flow", "OperatingCashFlow",
        "Cash Flow From Continuing Operating Activities",
        "CashFlowFromContinuingOperatingActivities",
        "CashFlowFromContinuingOperatingActivitiesContinuing",
    ),
    "Free Cash Flow": ("Free Cash Flow", "FreeCashFlow"),
    "Capital Expenditure": (
        "Capital Expenditure", "CapitalExpenditure",
        "Capital Expenditures", "CapitalExpenditures",
    ),
}


def _normalize_label(value):
    """Normalize statement labels so spaces, underscores and punctuation do not matter."""
    return re.sub(r"[^a-z0-9]", "", str(value).casefold())


def _safe_number(value):
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None


def _statement_to_periods(statement):
    """Convert a yfinance statement (rows=items, columns=periods) to records."""
    if not isinstance(statement, pd.DataFrame) or statement.empty:
        return {}

    normalized_index = {_normalize_label(index): index for index in statement.index}
    normalized_aliases = {
        metric: tuple(_normalize_label(alias) for alias in aliases)
        for metric, aliases in STATEMENT_FIELDS.items()
    }

    result = {}
    for label in statement.columns:
        try:
            period = pd.Timestamp(label).strftime("%Y")
        except (TypeError, ValueError):
            period = str(label)

        record = {}
        for output_name, aliases in normalized_aliases.items():
            value = None
            for alias in aliases:
                source_index = normalized_index.get(alias)
                if source_index is not None:
                    value = _safe_number(statement.loc[source_index, label])
                    if value is not None:
                        break
            record[output_name] = value
        result[period] = record
    return result


def build_financial_trends(income_statement, balance_sheet, cash_flow):
    """Build annual financial metrics and growth rates from three statements.

    Missing statement rows remain None. Growth is calculated only when the
    prior-period denominator is positive and available.
    """
    merged = {}
    for statement in (income_statement, balance_sheet, cash_flow):
        for period, values in _statement_to_periods(statement).items():
            target = merged.setdefault(period, {})
            for metric, value in values.items():
                if value is not None:
                    target[metric] = value
                else:
                    target.setdefault(metric, None)

    if not merged:
        raise ValueError("No annual financial statement data was returned for this stock.")

    rows = []
    sorted_periods = sorted(merged, key=lambda value: (not value.isdigit(), value))
    previous = None

    for period in sorted_periods:
        values = merged[period]
        row = {"Fiscal Year": period}
        row.update(values)

        revenue = values.get("Revenue")
        net_income = values.get("Net Income")
        operating_income = values.get("Operating Income")
        total_debt = values.get("Total Debt")
        total_equity = values.get("Total Equity")
        operating_cash_flow = values.get("Operating Cash Flow")
        free_cash_flow = values.get("Free Cash Flow")
        capital_expenditure = values.get("Capital Expenditure")

        # Some Yahoo Finance statements omit Free Cash Flow but provide
        # operating cash flow and capital expenditure.
        if (
            free_cash_flow is None
            and operating_cash_flow is not None
            and capital_expenditure is not None
        ):
            free_cash_flow = (
                operating_cash_flow + capital_expenditure
                if capital_expenditure <= 0
                else operating_cash_flow - capital_expenditure
            )
        row["Free Cash Flow"] = free_cash_flow

        prior_revenue = previous.get("Revenue") if previous else None
        prior_net_income = previous.get("Net Income") if previous else None

        row["Revenue Growth (%)"] = (
            ((revenue / prior_revenue) - 1) * 100
            if revenue is not None and prior_revenue not in (None, 0) and prior_revenue > 0
            else None
        )
        row["Net Income Growth (%)"] = (
            ((net_income / prior_net_income) - 1) * 100
            if net_income is not None and prior_net_income not in (None, 0) and prior_net_income > 0
            else None
        )
        row["Operating Margin (%)"] = (
            (operating_income / revenue) * 100
            if operating_income is not None and revenue not in (None, 0)
            else None
        )
        row["Net Profit Margin (%)"] = (
            (net_income / revenue) * 100
            if net_income is not None and revenue not in (None, 0)
            else None
        )
        row["Debt / Equity"] = (
            total_debt / total_equity
            if total_debt is not None and total_equity not in (None, 0)
            else None
        )

        rows.append(row)
        previous = values

    result = pd.DataFrame(rows)
    if result.empty:
        raise ValueError("Financial statements did not contain usable annual periods.")
    return result


def _get_statement(ticker, method_name, property_name):
    method = getattr(ticker, method_name, None)
    if callable(method):
        try:
            value = method(freq="yearly")
        except TypeError:
            value = method()
    else:
        value = getattr(ticker, property_name, None)
    return value if isinstance(value, pd.DataFrame) else pd.DataFrame()


@lru_cache(maxsize=64)
def fetch_financial_trends(symbol):
    """Fetch annual income, balance-sheet and cash-flow statements."""
    normalized_symbol = str(symbol).strip().upper()
    if not normalized_symbol:
        raise ValueError("A stock symbol is required.")

    try:
        yf = importlib.import_module("yfinance")
    except ImportError as error:
        raise RuntimeError(
            "yfinance is not installed. Install it with: pip install yfinance"
        ) from error

    ticker = yf.Ticker(normalized_symbol)
    income = _get_statement(ticker, "get_income_stmt", "income_stmt")
    balance = _get_statement(ticker, "get_balance_sheet", "balance_sheet")
    cash_flow = _get_statement(ticker, "get_cash_flow", "cash_flow")
    return build_financial_trends(income, balance, cash_flow)
