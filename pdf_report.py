"""PDF stock research report generation for the Streamlit application."""

from datetime import datetime, timezone
from io import BytesIO
import math

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, KeepTogether,
)


def _display(value, decimals=2):
    if value is None:
        return "Not available"
    try:
        number = float(value)
        if not math.isfinite(number):
            return "Not available"
        return f"{number:,.{decimals}f}"
    except (TypeError, ValueError):
        text = str(value).strip()
        return text if text else "Not available"


def _safe_text(value, max_length=500):
    if value is None:
        return "Not available"
    text = str(value).strip()
    return text[:max_length] if text else "Not available"


def _table(data, widths=None):
    table = Table(data, colWidths=widths, repeatRows=1, hAlign="LEFT")
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#243B53")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("LEADING", (0, 0), (-1, -1), 10),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#CBD5E1")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F1F5F9")]),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    return table


def create_stock_research_pdf(
    symbol,
    period,
    prices=None,
    fundamentals=None,
    health_result=None,
    financial_trends=None,
):
    """Create a PDF using only data supplied by the caller; missing data is labelled."""
    fundamentals = fundamentals or {}
    prices = prices if isinstance(prices, pd.DataFrame) else pd.DataFrame()
    financial_trends = (
        financial_trends if isinstance(financial_trends, pd.DataFrame) else pd.DataFrame()
    )

    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=17 * mm,
        leftMargin=17 * mm,
        topMargin=16 * mm,
        bottomMargin=17 * mm,
        title=f"{symbol} Stock Research Report",
        author="Stock Market Analysis System",
    )

    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="ReportTitle", parent=styles["Title"], alignment=TA_CENTER,
        textColor=colors.HexColor("#17324D"), spaceAfter=5,
    ))
    styles.add(ParagraphStyle(
        name="SectionHeading", parent=styles["Heading2"],
        textColor=colors.HexColor("#245B83"), spaceBefore=12, spaceAfter=6,
    ))
    styles.add(ParagraphStyle(
        name="SmallNote", parent=styles["BodyText"], fontSize=8,
        leading=10, textColor=colors.HexColor("#52606D"),
    ))

    story = [
        Paragraph("Stock Research Report", styles["ReportTitle"]),
        Paragraph(_safe_text(symbol), styles["Heading2"]),
        Paragraph(
            f"Analysis period: {_safe_text(period)} | "
            f"Generated: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}",
            styles["SmallNote"],
        ),
        Spacer(1, 8),
    ]

    story.append(Paragraph("1. Company Overview", styles["SectionHeading"]))
    overview = [
        ["Field", "Reported information"],
        ["Company", _safe_text(fundamentals.get("Company Name"))],
        ["Sector", _safe_text(fundamentals.get("Sector"))],
        ["Industry", _safe_text(fundamentals.get("Industry"))],
        ["Exchange", _safe_text(fundamentals.get("Exchange"))],
        ["Currency", _safe_text(fundamentals.get("Currency"))],
    ]
    story.append(_table(overview, [45 * mm, 130 * mm]))

    summary = fundamentals.get("Business Summary")
    if summary:
        story.extend([
            Spacer(1, 6),
            Paragraph("<b>Business summary</b>", styles["BodyText"]),
            Paragraph(_safe_text(summary, 1800).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"),
                      styles["SmallNote"]),
        ])

    story.append(Paragraph("2. Market and Price Snapshot", styles["SectionHeading"]))
    snapshot = [["Metric", "Value"]]
    if not prices.empty and "Close" in prices.columns:
        close = pd.to_numeric(prices["Close"], errors="coerce").dropna()
        if not close.empty:
            latest = float(close.iloc[-1])
            first = float(close.iloc[0])
            period_return = ((latest / first) - 1) * 100 if first else None
            snapshot.extend([
                ["Latest available close", _display(latest)],
                ["First close in selected period", _display(first)],
                ["Period price change (%)", _display(period_return)],
                ["Observations", str(len(close))],
            ])
        else:
            snapshot.append(["Price history", "No valid closing prices supplied"])
    else:
        snapshot.append(["Price history", "Not available"])

    for label, key in [
        ("52-week high", "52-Week High"),
        ("52-week low", "52-Week Low"),
        ("Beta", "Beta"),
        ("Market capitalization", "Market Capitalization"),
    ]:
        if fundamentals.get(key) is not None:
            snapshot.append([label, _display(fundamentals.get(key))])
    story.append(_table(snapshot, [75 * mm, 100 * mm]))

    story.append(Paragraph("3. Fundamental Metrics", styles["SectionHeading"]))
    fundamental_keys = [
        "Trailing P/E", "Forward P/E", "Price to Book", "Price to Sales",
        "PEG Ratio", "Enterprise Value / EBITDA", "Profit Margin",
        "Operating Margin", "Gross Margin", "Return on Equity",
        "Return on Assets", "Debt to Equity", "Current Ratio",
        "Quick Ratio", "Revenue Growth", "Earnings Growth", "Dividend Yield",
    ]
    fundamental_rows = [["Metric", "Value"]]
    for key in fundamental_keys:
        value = fundamentals.get(key)
        fundamental_rows.append([key, _display(value) if value is not None else "Not available"])
    story.append(_table(fundamental_rows, [75 * mm, 100 * mm]))

    story.append(Paragraph("4. Explainable Stock Health Score", styles["SectionHeading"]))
    if isinstance(health_result, dict):
        score_rows = [
            ["Measure", "Result"],
            ["Overall score", f"{_display(health_result.get('score'), 1)} / 100"],
            ["Assessment", _safe_text(health_result.get("label"))],
            ["Data coverage", f"{_display(health_result.get('coverage_percent'), 1)}%"],
        ]
        story.append(_table(score_rows, [75 * mm, 100 * mm]))

        components = health_result.get("components") or []
        if components:
            component_rows = [["Component", "Weight", "Score", "Available metrics"]]
            for component in components:
                score = component.get("score")
                score_text = f"{_display(score, 1)} / 100" if score is not None else "Not available"
                component_rows.append([
                    _safe_text(component.get("name")),
                    f"{_display(component.get('weight'), 0)}%",
                    score_text,
                    f"{component.get('available_metrics', '—')} / {component.get('total_metrics', '—')}",
                ])
            story.append(Spacer(1, 5))
            story.append(_table(component_rows, [52 * mm, 25 * mm, 42 * mm, 56 * mm]))

        methodology = health_result.get("methodology")
        if methodology:
            story.extend([
                Spacer(1, 5),
                Paragraph("<b>Methodology</b>", styles["BodyText"]),
                Paragraph(
                    _safe_text(methodology, 1600).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"),
                    styles["SmallNote"],
                ),
            ])
    else:
        story.append(Paragraph("Health score was not included in this report.", styles["BodyText"]))

    story.append(Paragraph("5. Annual Financial Trends", styles["SectionHeading"]))
    if not financial_trends.empty:
        wanted = [
            "Fiscal Year", "Revenue", "Revenue Growth (%)", "Operating Income",
            "Net Income", "Net Income Growth (%)", "Total Debt",
            "Operating Cash Flow", "Free Cash Flow",
        ]
        columns = [column for column in wanted if column in financial_trends.columns]
        rows = [[str(column) for column in columns]]
        for _, record in financial_trends[columns].tail(6).iterrows():
            rows.append([
                _safe_text(record[column], 40) if column == "Fiscal Year"
                else _display(record[column], 1)
                for column in columns
            ])
        story.append(_table(rows))
    else:
        story.append(Paragraph("Annual financial statements were not included in this report.", styles["BodyText"]))

    story.append(Paragraph("6. Data Limitations and Disclaimer", styles["SectionHeading"]))
    disclaimer = (
        "This report is generated from data supplied to the application by its configured "
        "market-data provider. Data may be delayed, incomplete, revised, or unavailable for "
        "some securities. Missing values are identified as not available and are not estimates. "
        "Historical performance and rule-based health scores do not predict future returns. "
        "This report is for educational and informational purposes only and is not investment "
        "advice or a recommendation to buy or sell any security."
    )
    story.append(Paragraph(disclaimer, styles["SmallNote"]))

    def add_footer(canvas, document):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.HexColor("#64748B"))
        canvas.drawString(17 * mm, 9 * mm, "Stock Market Analysis System · Educational report")
        canvas.drawRightString(A4[0] - 17 * mm, 9 * mm, f"Page {document.page}")
        canvas.restoreState()

    doc.build(story, onFirstPage=add_footer, onLaterPages=add_footer)
    return buffer.getvalue()
