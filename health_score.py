"""Transparent, rule-based stock health scoring for educational analysis."""

import math

import numpy as np
import pandas as pd


COMPONENT_WEIGHTS = {
    "Technical Strength": 30,
    "Fundamental Strength": 30,
    "Financial Health": 20,
    "Historical Risk": 20,
}


def _number(value):
    """Return a finite float, or None for missing/invalid values."""
    if value is None:
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None


def _metric(label, value, score, explanation):
    return {
        "Metric": label,
        "Value": value,
        "Score": score,
        "Explanation": explanation,
    }


def _score_from_rules(value, rules):
    """Apply ordered (upper-bound, score, explanation) rules."""
    number = _number(value)
    if number is None:
        return None, "Not available"
    for upper_bound, score, explanation in rules:
        if upper_bound is None or number <= upper_bound:
            return score, explanation
    return 0, "Outside the scoring ranges"


def _component(name, weight, metrics):
    available = [item for item in metrics if item["Score"] is not None]
    if not available:
        return {
            "name": name,
            "weight": weight,
            "score": None,
            "available_metrics": 0,
            "total_metrics": len(metrics),
            "details": metrics,
        }
    score = sum(item["Score"] for item in available) / len(available)
    return {
        "name": name,
        "weight": weight,
        "score": round(score, 2),
        "available_metrics": len(available),
        "total_metrics": len(metrics),
        "details": metrics,
    }


def calculate_stock_health_score(price_data, fundamental_report):
    """Calculate a 0-100 score and transparent component explanations.

    Missing metrics are excluded from their component average and the overall
    score is reweighted over available components. Coverage is reported so a
    score based on limited data is not presented as equally reliable.
    """
    if not isinstance(price_data, pd.DataFrame) or price_data.empty:
        raise ValueError("Valid historical price data is required.")
    if "Close" not in price_data.columns:
        raise ValueError("Historical price data must contain a Close column.")
    if not isinstance(fundamental_report, dict):
        raise ValueError("Fundamental report must be a dictionary.")

    close = pd.to_numeric(price_data["Close"], errors="coerce")
    latest_close = _number(close.dropna().iloc[-1]) if close.notna().any() else None
    if latest_close is None:
        raise ValueError("Historical data does not contain a valid closing price.")

    technical_metrics = []
    for column, label in [("MA20", "Price vs MA20"), ("MA50", "Price vs MA50")]:
        value = _number(price_data[column].iloc[-1]) if column in price_data else None
        if value is None:
            technical_metrics.append(_metric(label, None, None, "Not enough historical data."))
        elif latest_close > value:
            technical_metrics.append(_metric(label, latest_close, 100, f"Latest close is above {column}."))
        else:
            technical_metrics.append(_metric(label, latest_close, 0, f"Latest close is at or below {column}."))

    rsi = _number(price_data["RSI"].iloc[-1]) if "RSI" in price_data else None
    if rsi is None:
        rsi_score, rsi_note = None, "RSI is unavailable."
    elif 40 <= rsi <= 60:
        rsi_score, rsi_note = 100, "RSI is in the central 40–60 range."
    elif 30 <= rsi < 40 or 60 < rsi <= 70:
        rsi_score, rsi_note = 70, "RSI is in a moderately extended range."
    else:
        rsi_score, rsi_note = 35, "RSI is below 30 or above 70; momentum may be stretched."
    technical_metrics.append(_metric("RSI (14)", rsi, rsi_score, rsi_note))

    macd = _number(price_data["MACD"].iloc[-1]) if "MACD" in price_data else None
    signal = _number(price_data["Signal Line"].iloc[-1]) if "Signal Line" in price_data else None
    if macd is None or signal is None:
        technical_metrics.append(_metric("MACD vs Signal", None, None, "MACD or signal line is unavailable."))
    elif macd > signal:
        technical_metrics.append(_metric("MACD vs Signal", macd - signal, 100, "MACD is above its signal line."))
    else:
        technical_metrics.append(_metric("MACD vs Signal", macd - signal, 0, "MACD is at or below its signal line."))

    stoch = _number(price_data["Stochastic %K"].iloc[-1]) if "Stochastic %K" in price_data else None
    stoch_d = _number(price_data["Stochastic %D"].iloc[-1]) if "Stochastic %D" in price_data else None
    if stoch is None or stoch_d is None:
        technical_metrics.append(_metric("Stochastic %K vs %D", None, None, "Stochastic values are unavailable."))
    elif stoch > stoch_d:
        technical_metrics.append(_metric("Stochastic %K vs %D", stoch - stoch_d, 100, "%K is above %D."))
    else:
        technical_metrics.append(_metric("Stochastic %K vs %D", stoch - stoch_d, 0, "%K is at or below %D."))

    fundamentals = fundamental_report
    fundamental_metrics = []
    for key, rules in [
        ("Trailing P/E", [(0, 20, "Negative or zero P/E; interpretation is limited."), (15, 100, "P/E is at or below 15."), (25, 75, "P/E is between 15 and 25."), (40, 45, "P/E is between 25 and 40."), (None, 20, "P/E is above 40.")]),
        ("Price to Book", [(0, 20, "Negative or zero price-to-book; interpretation is limited."), (1, 100, "Price-to-book is at or below 1."), (3, 75, "Price-to-book is between 1 and 3."), (5, 45, "Price-to-book is between 3 and 5."), (None, 20, "Price-to-book is above 5.")]),
        ("Profit Margin", [(0, 20, "Profit margin is negative or zero."), (0.05, 65, "Profit margin is positive but below 5%."), (0.15, 100, "Profit margin is between 5% and 15%."), (None, 90, "Profit margin is above 15%.")]),
        ("Return on Equity", [(0, 20, "ROE is negative or zero."), (0.08, 55, "ROE is positive but below 8%."), (0.15, 80, "ROE is between 8% and 15%."), (None, 100, "ROE is above 15%.")]),
        ("Revenue Growth", [(0, 25, "Revenue growth is negative or zero."), (0.05, 60, "Revenue growth is positive but below 5%."), (0.15, 85, "Revenue growth is between 5% and 15%."), (None, 100, "Revenue growth is above 15%.")]),
    ]:
        value = _number(fundamentals.get(key))
        score, note = _score_from_rules(value, rules)
        fundamental_metrics.append(_metric(key, value, score, note if value is not None else "Metric not supplied by the data provider."))

    financial_metrics = []
    debt = _number(fundamentals.get("Debt to Equity"))
    debt_rules = [(50, 100, "Debt-to-equity is at or below 50."), (100, 80, "Debt-to-equity is between 50 and 100."), (200, 50, "Debt-to-equity is between 100 and 200."), (None, 20, "Debt-to-equity is above 200.")]
    score, note = _score_from_rules(debt, debt_rules)
    financial_metrics.append(_metric("Debt to Equity", debt, score, note if debt is not None else "Metric not supplied by the data provider."))

    for key, label, rules in [
        ("Current Ratio", "Current Ratio", [(1, 25, "Current ratio is below 1."), (1.5, 70, "Current ratio is between 1 and 1.5."), (None, 100, "Current ratio is at least 1.5.")]),
        ("Quick Ratio", "Quick Ratio", [(0.8, 35, "Quick ratio is below 0.8."), (1, 75, "Quick ratio is between 0.8 and 1."), (None, 100, "Quick ratio is at least 1.")]),
    ]:
        value = _number(fundamentals.get(key))
        score, note = _score_from_rules(value, rules)
        financial_metrics.append(_metric(label, value, score, note if value is not None else "Metric not supplied by the data provider."))

    returns = close.pct_change().replace([np.inf, -np.inf], np.nan).dropna()
    volatility = _number(returns.std() * np.sqrt(252) * 100) if len(returns) >= 2 else None
    if volatility is None:
        vol_score, vol_note = None, "Not enough valid daily returns to estimate volatility."
    else:
        vol_score, vol_note = _score_from_rules(volatility, [(15, 100, "Annualized volatility is at or below 15%."), (25, 75, "Annualized volatility is between 15% and 25%."), (40, 45, "Annualized volatility is between 25% and 40%."), (None, 20, "Annualized volatility is above 40%.")])

    running_peak = close.cummax()
    drawdown = ((close / running_peak) - 1) * 100
    max_drawdown = _number(drawdown.min())
    if max_drawdown is None:
        dd_score, dd_note = None, "Maximum drawdown is unavailable."
    else:
        dd_score, dd_note = _score_from_rules(abs(max_drawdown), [(10, 100, "Maximum drawdown is at most 10%."), (20, 75, "Maximum drawdown is between 10% and 20%."), (35, 45, "Maximum drawdown is between 20% and 35%."), (None, 20, "Maximum drawdown exceeds 35%.")])

    risk_metrics = [
        _metric("Annualized Volatility (%)", volatility, vol_score, vol_note),
        _metric("Maximum Drawdown (%)", max_drawdown, dd_score, dd_note),
    ]

    components = [
        _component("Technical Strength", COMPONENT_WEIGHTS["Technical Strength"], technical_metrics),
        _component("Fundamental Strength", COMPONENT_WEIGHTS["Fundamental Strength"], fundamental_metrics),
        _component("Financial Health", COMPONENT_WEIGHTS["Financial Health"], financial_metrics),
        _component("Historical Risk", COMPONENT_WEIGHTS["Historical Risk"], risk_metrics),
    ]

    available = [item for item in components if item["score"] is not None]
    if not available:
        raise ValueError("There is not enough data to calculate a stock health score.")
    effective_weight = sum(item["weight"] for item in available)
    overall = sum(item["score"] * item["weight"] for item in available) / effective_weight
    available_metric_count = sum(item["available_metrics"] for item in components)
    total_metric_count = sum(item["total_metrics"] for item in components)

    return {
        "score": round(overall, 2),
        "label": "Strong" if overall >= 75 else "Moderate" if overall >= 50 else "Weak",
        "coverage_percent": round(available_metric_count / total_metric_count * 100, 1),
        "available_metrics": available_metric_count,
        "total_metrics": total_metric_count,
        "components": components,
        "methodology": (
            "Each available metric is scored using documented rules. Metrics are averaged within "
            "their component; the component weights are 30% technical, 30% fundamental, "
            "20% financial health and 20% historical risk. Missing metrics are excluded and "
            "the remaining component weights are proportionally rescaled. Coverage shows "
            "the share of metrics with usable data."
        ),
    }
