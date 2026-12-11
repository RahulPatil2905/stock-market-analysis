from indicators import calculate_indicators
from advanced_indicators import calculate_advanced_indicators
from fundamental_service import fetch_fundamental_report
from health_score import calculate_stock_health_score
from data_service import download_stock_data
from stock_universe import get_nse_equities
from peer_comparison import build_peer_comparison
from financial_trends import fetch_financial_trends
from watchlist_intelligence import build_watchlist_intelligence
from pdf_report import create_stock_research_pdf
from database import (
    initialize_database,
    save_analysis,
    add_to_watchlist,
    remove_from_watchlist,
    get_watchlist,
    get_analysis_history,
)
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import re


# --------------------------------------------------
# CONSISTENT PLOTLY CHART THEME
# --------------------------------------------------
def style_plotly_figure(fig):
    """Apply the workspace palette and prevent chart legends being clipped."""
    series_count = len(getattr(fig, "data", []))
    legend_config = (
        {
            "orientation": "h", "x": 0, "xanchor": "left",
            "y": 1.12, "yanchor": "bottom",
            "font": {"size": 10, "color": "#c7d8e6"},
            "bgcolor": "rgba(0,0,0,0)",
        }
        if series_count > 4
        else {
            "orientation": "v", "x": 1.02, "xanchor": "left",
            "y": 1, "yanchor": "top",
            "font": {"size": 10, "color": "#c7d8e6"},
            "bgcolor": "rgba(0,0,0,0)",
        }
    )
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#0c1d2d",
        plot_bgcolor="#0c1d2d",
        font={"family": "DM Sans, sans-serif", "color": "#dce8f2", "size": 12},
        legend=legend_config,
        margin={"l": 55, "r": 175 if series_count <= 4 else 30,
                "t": 95 if series_count > 4 else 35,
                "b": 85 if series_count > 4 else 55},
        hoverlabel={"bgcolor": "#132b3f", "bordercolor": "#2a5268",
                    "font": {"color": "#f4f8fc"}},
    )
    fig.update_xaxes(
        gridcolor="rgba(148,173,196,0.13)",
        zerolinecolor="rgba(148,173,196,0.2)",
        linecolor="rgba(148,173,196,0.2)",
        tickfont={"color": "#aebfd0"},
        title_font={"color": "#dce8f2"},
    )
    fig.update_yaxes(
        gridcolor="rgba(148,173,196,0.13)",
        zerolinecolor="rgba(148,173,196,0.2)",
        linecolor="rgba(148,173,196,0.2)",
        tickfont={"color": "#aebfd0"},
        title_font={"color": "#dce8f2"},
    )
    return fig




# --------------------------------------------------
# APPLICATION CONFIGURATION
# --------------------------------------------------

st.set_page_config(page_title="Stock Market Intelligence", page_icon="📈", layout="wide")
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
.stApp{background:radial-gradient(circle at 82% 0%,rgba(25,91,108,.18),transparent 28%),linear-gradient(145deg,#071321,#091827 58%,#071321);color:#edf5fb}
html,body,[class*="css"]{font-family:'DM Sans',sans-serif}.block-container{max-width:1500px;padding-top:2rem;padding-bottom:3rem}
h1,h2,h3{font-family:'Manrope',sans-serif!important;letter-spacing:-.035em}h1{font-size:2.25rem!important;font-weight:800!important}
[data-testid="stHeader"]{background:rgba(7,19,33,.82)}[data-testid="stSidebar"]{background:linear-gradient(180deg,#0b1a2a,#081523);border-right:1px solid rgba(148,173,196,.16)}
[data-testid="stMetric"]{background:linear-gradient(145deg,#132b3f,#0c1d2d);border:1px solid rgba(148,173,196,.16);padding:16px 18px;border-radius:16px}
[data-testid="stMetricLabel"]{color:#9bb1c4!important}[data-testid="stMetricValue"]{color:#f4f8fc!important;font-family:'Manrope',sans-serif}
.stButton>button,.stDownloadButton>button{border:1px solid rgba(39,199,181,.38);border-radius:10px;background:linear-gradient(135deg,#1cb9aa,#168e91);color:white;font-weight:700;padding:.55rem 1rem}
.stButton>button:hover,.stDownloadButton>button:hover{border-color:#65e5d6;color:white;transform:translateY(-1px)}
div[data-baseweb="input"] input,div[data-baseweb="select"]>div{background:#102338!important;border-color:#29445b!important;border-radius:10px!important;color:#edf5fb!important}
div[data-baseweb="select"] svg{fill:#b8cad8!important}
[data-testid="stRadio"]>div{gap:7px}
[data-testid="stRadio"] label{background:#0e2235;border:1px solid rgba(148,173,196,.14);padding:10px 12px;border-radius:10px;margin:0}
[data-testid="stRadio"] label:hover{border-color:#27c7b5;background:#123047}
[data-testid="stRadio"] label p{color:#d5e4ee;font-weight:600}
.section-intro{color:#9fb6c9;font-size:1rem;margin-top:-.35rem;margin-bottom:1.4rem}
.dashboard-card{background:linear-gradient(145deg,#132b3f,#0c1d2d);border:1px solid rgba(148,173,196,.16);border-radius:16px;padding:18px 20px;min-height:118px}
.dashboard-label{color:#9bb1c4;font-size:.82rem;font-weight:600;letter-spacing:.04em}
.dashboard-value{color:#f4f8fc;font-family:'Manrope',sans-serif;font-size:1.65rem;font-weight:800;margin-top:9px}

[data-testid="stDataFrame"],[data-testid="stExpander"]{border:1px solid rgba(148,173,196,.16);border-radius:12px;overflow:hidden}hr{border-color:rgba(148,173,196,.16)!important}
.page-heading{padding:6px 0 10px}.page-heading h2{font-size:2rem;margin:.25rem 0 .65rem}.hero{padding:28px 32px;border-radius:20px;background:linear-gradient(115deg,#143348,#0c1f30);border:1px solid rgba(39,199,181,.22);margin-bottom:26px}.eyebrow{color:#4ed9c9;font-size:.72rem;font-weight:800;letter-spacing:.17em;text-transform:uppercase}.hero p{color:#a9bfd1;margin:8px 0 0;font-size:1rem}
.navlinks a{display:block;padding:9px 12px;margin:4px 0;border:1px solid rgba(148,173,196,.13);border-radius:9px;color:#c5d5e2;text-decoration:none;font-size:.9rem;background:rgba(15,34,52,.55)}.navlinks a:hover{border-color:#27c7b5;color:#fff;background:rgba(39,199,181,.1)}
@media(max-width:760px){.block-container{padding:1rem}.hero{padding:22px}h1{font-size:1.8rem!important}}

/* V4 visual polish: consistent controls, sidebar and page rhythm */
:root{color-scheme:dark}
.stApp, [data-testid="stAppViewContainer"]{background-color:#071321}
[data-testid="stSidebar"]>div:first-child{background:linear-gradient(180deg,#0b1b2b 0%,#081523 100%)}
[data-testid="stSidebar"] [data-testid="stVerticalBlock"]{gap:.75rem}
[data-testid="stSidebar"] h2,[data-testid="stSidebar"] h3{color:#eaf3fa!important;letter-spacing:-.02em}
[data-testid="stSidebar"] [data-testid="stExpander"]{background:#0d2032;border:1px solid #294257;border-radius:12px}
[data-testid="stSidebar"] [data-testid="stExpander"] summary{color:#dceaf4;font-weight:600}
/* Premium workspace navigation */
[data-testid="stSidebar"] [data-testid="stRadio"] > label{display:none}
[data-testid="stSidebar"] [data-testid="stRadio"] > div{gap:7px!important}
[data-testid="stSidebar"] [data-testid="stRadio"] label{min-height:46px;align-items:center;display:flex;gap:11px;padding:10px 13px;margin:0;border-radius:11px;border:1px solid rgba(126,159,184,.13);background:linear-gradient(110deg,rgba(17,39,58,.88),rgba(12,30,46,.72));transition:all .18s ease;box-shadow:inset 0 1px 0 rgba(255,255,255,.025)}
[data-testid="stSidebar"] [data-testid="stRadio"] label:hover{transform:translateX(2px);border-color:rgba(61,218,202,.42);background:linear-gradient(110deg,rgba(23,57,76,.95),rgba(13,39,55,.9))}
[data-testid="stSidebar"] [data-testid="stRadio"] label[data-checked="true"]{background:linear-gradient(105deg,rgba(27,185,170,.23),rgba(17,54,72,.96));border-color:rgba(61,218,202,.68);box-shadow:inset 3px 0 0 #35d5c3,0 5px 16px rgba(0,0,0,.12)}
[data-testid="stSidebar"] [data-testid="stRadio"] label p{color:#bfd0dd!important;font-size:.9rem;font-weight:600;letter-spacing:.005em}
[data-testid="stSidebar"] [data-testid="stRadio"] label[data-checked="true"] p{color:#f5fffe!important;font-weight:700}
[data-testid="stSidebar"] [data-testid="stRadio"] label div[role="radio"]{border-color:#54748a!important}
[data-testid="stSidebar"] [data-testid="stRadio"] label[data-checked="true"] div[role="radio"]{border-color:#42d7c5!important;background:#42d7c5!important}
.sidebar-brand{padding:13px 12px 16px;margin:0 0 18px;border:1px solid rgba(61,218,202,.2);border-radius:14px;background:linear-gradient(135deg,rgba(20,58,77,.88),rgba(10,29,45,.9));box-shadow:0 8px 22px rgba(0,0,0,.12)}
.sidebar-brand-mark{display:flex;align-items:center;gap:10px;color:#f3f8fc;font-family:'Manrope',sans-serif;font-size:1rem;font-weight:800;letter-spacing:-.02em}
.sidebar-brand-icon{display:grid;place-items:center;width:34px;height:34px;border-radius:10px;background:linear-gradient(135deg,#26c8b7,#168d9a);color:#06202b;font-size:1.05rem}
.sidebar-brand-sub{margin:7px 0 0 44px;color:#91aabd;font-size:.7rem;letter-spacing:.12em;text-transform:uppercase;font-weight:700}
.sidebar-section-label{margin:18px 0 9px;color:#6f91a8;font-size:.68rem;font-weight:800;letter-spacing:.16em;text-transform:uppercase}

/* Inputs and dropdowns: remove the brown default widget surface */
div[data-baseweb="input"]>div,div[data-baseweb="textarea"]>div,
div[data-baseweb="select"]>div{background:#102338!important;border:1px solid #29465d!important;border-radius:10px!important;box-shadow:none!important}
div[data-baseweb="input"] input,div[data-baseweb="textarea"] textarea,
div[data-baseweb="select"] input{color:#edf5fb!important;background:transparent!important}
div[data-baseweb="select"] svg{fill:#b9d0df!important}
div[data-baseweb="select"] [role="combobox"]{color:#edf5fb!important}
ul[data-testid="stSelectboxVirtualDropdown"],div[data-baseweb="popover"] ul{background:#102338!important;border:1px solid #35536b!important}
div[data-baseweb="popover"] li{background:#102338!important;color:#eaf3fa!important}
div[data-baseweb="popover"] li:hover{background:#174057!important}
div[data-baseweb="popover"] [aria-selected="true"]{background:#155064!important;color:#fff!important}
[data-testid="stDateInput"] input,[data-testid="stNumberInput"] input{background:#102338!important;color:#edf5fb!important}

/* Consistent cards, alerts, tables and section spacing */
[data-testid="stAlert"]{border-radius:12px;border:1px solid rgba(148,173,196,.18)}
[data-testid="stDataFrame"]{background:#0c1d2d;border-radius:12px}
[data-testid="stExpander"]{background:rgba(13,32,49,.55)}
[data-testid="stMetric"]{min-height:112px;display:flex;justify-content:center}
[data-testid="stPlotlyChart"]{background:linear-gradient(145deg,rgba(15,34,51,.55),rgba(8,22,35,.35));border:1px solid rgba(148,173,196,.12);border-radius:14px;padding:8px 8px 2px}
[data-testid="stMarkdownContainer"] p{line-height:1.6}
.page-heading{margin-bottom:1.2rem}
.stButton>button:focus-visible,.stDownloadButton>button:focus-visible{outline:2px solid #55e1d2;outline-offset:3px}

/* Keep the app comfortable on narrower screens */
@media(max-width:900px){.block-container{padding-left:1.25rem;padding-right:1.25rem}[data-testid="stMetric"]{padding:13px}}
@media(prefers-reduced-motion:reduce){*,*::before,*::after{transition:none!important;scroll-behavior:auto!important}}
.app-footer{display:flex;justify-content:space-between;gap:24px;align-items:flex-start;padding:18px 2px 8px;border-top:1px solid rgba(148,173,196,.18);color:#9fb5c7;font-size:.82rem;margin-top:12px}
.app-footer strong{color:#4ed9c9;letter-spacing:.12em;font-size:.72rem}
.app-footer-note{max-width:650px;text-align:right;line-height:1.55}
@media(max-width:760px){.app-footer{display:block}.app-footer-note{text-align:left;margin-top:10px}}

/* V6 navigation refinement: compact, icon-led fintech sidebar */
[data-testid="stSidebar"] [data-testid="stRadio"] > div {
    display: flex !important;
    flex-direction: column !important;
    gap: 6px !important;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label {
    position: relative !important;
    display: flex !important;
    align-items: center !important;
    min-height: 40px !important;
    padding: 8px 12px 8px 15px !important;
    margin: 0 !important;
    border: 1px solid transparent !important;
    border-radius: 9px !important;
    background: transparent !important;
    box-shadow: none !important;
    transition: background .16s ease, border-color .16s ease, color .16s ease !important;
}
/* Hide the default radio indicator so navigation reads like a website menu. */
[data-testid="stSidebar"] [data-testid="stRadio"] label [role="radio"] {
    display: none !important;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label > div {
    margin-left: 0 !important;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label p {
    margin: 0 !important;
    color: #aebfd0 !important;
    font-size: .88rem !important;
    font-weight: 600 !important;
    letter-spacing: .005em !important;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    background: rgba(34, 69, 91, .55) !important;
    border-color: rgba(117, 158, 184, .18) !important;
    transform: none !important;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label[data-checked="true"] {
    background: linear-gradient(100deg, rgba(28, 190, 174, .19), rgba(20, 54, 72, .72)) !important;
    border-color: rgba(57, 211, 195, .34) !important;
    box-shadow: inset 3px 0 0 #32cdbb !important;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label[data-checked="true"] p {
    color: #f2fffd !important;
    font-weight: 700 !important;
}
[data-testid="stSidebar"] [data-testid="stRadio"] > label {
    display: none !important;
}
[data-testid="stSidebar"] [data-testid="stRadio"] {
    padding-top: 2px !important;
}
[data-testid="stSidebar"] .sidebar-section-label {
    margin: 20px 0 10px !important;
}
[data-testid="stSidebar"] [data-testid="stButton"] > button {
    min-height: 40px !important;
    border-radius: 9px !important;
}
@media (max-width: 760px) {
    [data-testid="stSidebar"] [data-testid="stRadio"] label {
        min-height: 42px !important;
    }
}

/* V5 final refinement: consistent navy controls, data grid and chart surfaces */
[data-testid="stAppViewContainer"] [data-baseweb="select"] > div,
[data-testid="stAppViewContainer"] [data-baseweb="input"] > div,
[data-testid="stAppViewContainer"] [data-baseweb="textarea"] > div,
[data-testid="stAppViewContainer"] [data-baseweb="base-input"] {
    background-color: #102338 !important;
    border: 1px solid #31516a !important;
    border-radius: 10px !important;
    box-shadow: none !important;
}
[data-testid="stAppViewContainer"] [data-baseweb="select"] [role="combobox"],
[data-testid="stAppViewContainer"] [data-baseweb="input"] input,
[data-testid="stAppViewContainer"] [data-baseweb="textarea"] textarea {
    background-color: transparent !important;
    color: #edf5fb !important;
}
[data-testid="stAppViewContainer"] [data-baseweb="select"] svg {fill:#c7d8e6!important}
[data-testid="stAppViewContainer"] [data-baseweb="popover"],
[data-testid="stAppViewContainer"] [data-baseweb="popover"] ul,
[data-testid="stAppViewContainer"] [data-baseweb="popover"] li {
    background:#102338!important;color:#edf5fb!important;
}
[data-testid="stAppViewContainer"] [data-baseweb="popover"] li:hover,
[data-testid="stAppViewContainer"] [aria-selected="true"] {
    background:#174057!important;color:#fff!important;
}
[data-testid="stDataFrame"],[data-testid="stDataEditor"] {
    background:#0c1d2d!important;border:1px solid rgba(148,173,196,.18)!important;
    border-radius:12px!important;
}
[data-testid="stPlotlyChart"] {
    background:#0c1d2d!important;border:1px solid rgba(148,173,196,.18)!important;
    border-radius:14px!important;padding:8px!important;
}


/* V8: compact button-based navigation with a clear selected state */
[data-testid="stSidebar"] .nav-group-label {
    margin: 17px 0 7px !important;
    padding-left: 3px;
    color: #7897ad !important;
    font-size: .65rem !important;
    letter-spacing: .17em !important;
}
[data-testid="stSidebar"] [data-testid="stButton"] > button {
    min-height: 38px !important;
    padding: .42rem .72rem !important;
    border-radius: 9px !important;
    text-align: left !important;
    font-size: .86rem !important;
    font-weight: 600 !important;
    transition: background .16s ease, border-color .16s ease, transform .16s ease !important;
}
[data-testid="stSidebar"] [data-testid="stButton"] > button[kind="secondary"] {
    color: #b8cad8 !important;
    background: rgba(13, 32, 49, .52) !important;
    border: 1px solid rgba(126, 159, 184, .12) !important;
    box-shadow: none !important;
}
[data-testid="stSidebar"] [data-testid="stButton"] > button[kind="secondary"]:hover {
    color: #f3fbff !important;
    background: rgba(25, 59, 78, .72) !important;
    border-color: rgba(61, 218, 202, .35) !important;
    transform: translateX(2px);
}
[data-testid="stSidebar"] [data-testid="stButton"] > button[kind="primary"] {
    color: #f4fffd !important;
    background: linear-gradient(100deg, rgba(27, 185, 170, .25), rgba(17, 54, 72, .96)) !important;
    border: 1px solid rgba(61, 218, 202, .55) !important;
    box-shadow: inset 3px 0 0 #35d5c3, 0 4px 14px rgba(0, 0, 0, .10) !important;
}
[data-testid="stSidebar"] [data-testid="stButton"] > button p {
    text-align: left !important;
}

/* V10: final sidebar refinement — controls, rhythm and navigation */
[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {
    gap: .48rem !important;
}
[data-testid="stSidebar"] .sidebar-brand {
    padding: 11px 12px 12px !important;
    margin-bottom: 12px !important;
}
[data-testid="stSidebar"] .sidebar-section-label {
    margin: 13px 0 6px !important;
}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] hr,
[data-testid="stSidebar"] hr {
    margin: .65rem 0 .8rem !important;
    border-color: rgba(126, 159, 184, .16) !important;
}
/* Streamlit/BaseWeb controls have several nested surfaces; style each layer
   so browser defaults cannot reintroduce the brown input background. */
[data-testid="stSidebar"] [data-baseweb="input"],
[data-testid="stSidebar"] [data-baseweb="base-input"],
[data-testid="stSidebar"] [data-baseweb="select"] {
    background: #102338 !important;
    border-radius: 10px !important;
}
[data-testid="stSidebar"] [data-baseweb="input"] > div,
[data-testid="stSidebar"] [data-baseweb="base-input"] > div,
[data-testid="stSidebar"] [data-baseweb="select"] > div {
    background: #102338 !important;
    border: 1px solid #31516a !important;
    border-radius: 10px !important;
    box-shadow: none !important;
}
[data-testid="stSidebar"] [data-baseweb="input"] input,
[data-testid="stSidebar"] [data-baseweb="base-input"] input,
[data-testid="stSidebar"] [data-baseweb="select"] input,
[data-testid="stSidebar"] [data-baseweb="select"] [role="combobox"] {
    background: transparent !important;
    color: #edf5fb !important;
    -webkit-text-fill-color: #edf5fb !important;
}
[data-testid="stSidebar"] [data-baseweb="select"] svg {
    fill: #b9d0df !important;
}
[data-testid="stSidebar"] [data-baseweb="input"] > div:focus-within,
[data-testid="stSidebar"] [data-baseweb="select"] > div:focus-within {
    border-color: #35cbbb !important;
    box-shadow: 0 0 0 1px rgba(53, 203, 187, .18) !important;
}
[data-testid="stSidebar"] [data-testid="stExpander"] {
    margin-bottom: 2px !important;
}
/* Keep navigation cards aligned consistently, including their icon glyphs. */
[data-testid="stSidebar"] [data-testid="stButton"] > button {
    display: flex !important;
    justify-content: flex-start !important;
    align-items: center !important;
    gap: .55rem !important;
    min-height: 37px !important;
    padding: .38rem .72rem !important;
    text-align: left !important;
    line-height: 1.25 !important;
}
[data-testid="stSidebar"] [data-testid="stButton"] > button > div {
    width: 100% !important;
    justify-content: flex-start !important;
}
[data-testid="stSidebar"] [data-testid="stButton"] > button p {
    width: 100% !important;
    text-align: left !important;
    margin: 0 !important;
}
[data-testid="stSidebar"] [data-testid="stButton"] > button[kind="primary"] {
    background: linear-gradient(105deg, rgba(24, 153, 145, .24), rgba(16, 48, 65, .92)) !important;
    border-color: rgba(61, 218, 202, .48) !important;
    box-shadow: inset 3px 0 0 #35cbbb !important;
}
@media (max-width: 760px) {
    [data-testid="stSidebar"] .sidebar-brand { padding: 10px !important; }
    [data-testid="stSidebar"] [data-testid="stButton"] > button { min-height: 40px !important; }
}


/* V11: spacing and control-surface corrections based on V10 browser screenshots */
[data-testid="stSidebar"] .nav-group-label {
    display: block !important;
    box-sizing: border-box !important;
    width: 100% !important;
    clear: both !important;
    line-height: 1.45 !important;
    margin: 20px 0 11px !important;
    padding: 0 3px 2px !important;
}
[data-testid="stSidebar"] .nav-group-label:first-child {
    margin-top: 13px !important;
}
[data-testid="stSidebar"] [data-testid="stButton"] {
    margin-top: 1px !important;
    margin-bottom: 2px !important;
}
[data-testid="stSidebar"] [data-testid="stButton"] > button {
    margin: 0 !important;
}
/* BaseWeb select uses nested surfaces for the value and dropdown-arrow area.
   Apply the same navy surface to each layer to eliminate the brown segment. */
[data-testid="stSidebar"] [data-baseweb="select"] > div,
[data-testid="stSidebar"] [data-baseweb="select"] > div > div,
[data-testid="stSidebar"] [data-baseweb="select"] > div > div > div,
[data-testid="stSidebar"] [data-baseweb="select"] [role="combobox"],
[data-testid="stSidebar"] [data-baseweb="select"] [aria-hidden="true"] {
    background-color: #102338 !important;
    border-color: #31516a !important;
    box-shadow: none !important;
}
[data-testid="stSidebar"] [data-baseweb="select"] svg {
    color: #c7d8e6 !important;
    fill: #c7d8e6 !important;
}
[data-testid="stSidebar"] [data-baseweb="select"]:focus-within > div {
    border-color: #35cbbb !important;
    box-shadow: 0 0 0 1px rgba(53, 203, 187, .18) !important;
}
[data-testid="stSidebar"] [data-baseweb="input"] > div,
[data-testid="stSidebar"] [data-baseweb="base-input"] > div {
    border-color: #31516a !important;
    box-shadow: none !important;
}
[data-testid="stSidebar"] [data-baseweb="input"]:focus-within > div,
[data-testid="stSidebar"] [data-baseweb="base-input"]:focus-within > div {
    border-color: #35cbbb !important;
    box-shadow: 0 0 0 1px rgba(53, 203, 187, .18) !important;
}

/* V12: force every sidebar control layer onto the same navy surface. */
[data-testid="stSidebar"] div[data-baseweb="input"] > div,
[data-testid="stSidebar"] div[data-baseweb="base-input"] > div,
[data-testid="stSidebar"] div[data-baseweb="select"] > div,
[data-testid="stSidebar"] div[data-baseweb="select"] > div > div,
[data-testid="stSidebar"] div[data-baseweb="select"] > div > div > div,
[data-testid="stSidebar"] div[data-baseweb="select"] [role="combobox"] {
    background: #102338 !important;
    background-color: #102338 !important;
    border-color: #31516a !important;
    box-shadow: none !important;
}
[data-testid="stSidebar"] div[data-baseweb="input"] input,
[data-testid="stSidebar"] div[data-baseweb="base-input"] input,
[data-testid="stSidebar"] div[data-baseweb="select"] input,
[data-testid="stSidebar"] div[data-baseweb="select"] [role="combobox"] {
    color: #edf5fb !important;
    -webkit-text-fill-color: #edf5fb !important;
    background: transparent !important;
}
[data-testid="stSidebar"] div[data-baseweb="select"] svg {
    color: #c7d8e6 !important;
    fill: #c7d8e6 !important;
}
[data-testid="stSidebar"] div[data-baseweb="select"]:focus-within > div,
[data-testid="stSidebar"] div[data-baseweb="input"]:focus-within > div {
    border-color: #35cbbb !important;
    box-shadow: 0 0 0 1px rgba(53, 203, 187, .2) !important;
}
/* Keep the analysis action prominent and full width in the sidebar. */
[data-testid="stSidebar"] [data-testid="stButton"] > button {
    width: 100% !important;
}
[data-testid="stSidebar"] [data-testid="stButton"] > button[kind="primary"] {
    color: #f5fffe !important;
    background: linear-gradient(105deg, #18a99d, #117f83) !important;
    border: 1px solid rgba(82, 231, 213, .62) !important;
    box-shadow: 0 5px 16px rgba(10, 139, 132, .2) !important;
}
[data-testid="stSidebar"] [data-testid="stButton"] > button[kind="primary"]:hover {
    background: linear-gradient(105deg, #20bcae, #15969a) !important;
    border-color: #70eee0 !important;
}

</style>
<div class="hero"><div class="eyebrow">Market intelligence workspace</div><h1>Stock Market Intelligence</h1><p>A focused workspace for Indian equity research, technical analysis and company intelligence.</p></div>
""",unsafe_allow_html=True)


initialize_database()


# --------------------------------------------------
# STOCK SYMBOL VALIDATION
# --------------------------------------------------

def validate_symbol(symbol):

    symbol = symbol.strip().upper()

    if not symbol:
        return None

    if not re.fullmatch(
        r"[A-Z0-9^=.-]{1,30}",
        symbol
    ):
        return None

    return symbol


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

st.sidebar.markdown(
    '<div class="sidebar-brand"><div class="sidebar-brand-mark">'
    '<span class="sidebar-brand-icon">↗</span> MARKET INTELLIGENCE'
    '</div><div class="sidebar-brand-sub">Indian equity research</div></div>',
    unsafe_allow_html=True,
)
st.sidebar.markdown('<div class="sidebar-section-label">Stock workspace</div>', unsafe_allow_html=True)
st.sidebar.header("Stock Selection")

if "stock_symbol_input" not in st.session_state:
    st.session_state.stock_symbol_input = "RELIANCE.NS"

with st.sidebar.expander("Browse listed NSE stocks", expanded=False):
    stock_search = st.text_input(
        "Search by company name or symbol",
        key="nse_stock_search"
    )
    try:
        nse_equities, stock_list_source = get_nse_equities()
        st.caption(f"{len(nse_equities):,} symbols available · {stock_list_source}")
        if stock_search.strip():
            query = stock_search.strip().casefold()
            matches = nse_equities[
                nse_equities["Symbol"].str.casefold().str.contains(query, regex=False)
                | nse_equities["Company"].str.casefold().str.contains(query, regex=False)
            ].head(100)
        else:
            matches = nse_equities.head(100)

        if not matches.empty:
            selected_stock = st.selectbox(
                "Select a stock",
                options=matches["Yahoo Symbol"].tolist(),
                format_func=lambda value: (
                    f"{value.replace('.NS', '')} — "
                    f"{matches.loc[matches['Yahoo Symbol'] == value, 'Company'].iloc[0]}"
                ),
                key="selected_nse_stock"
            )
            if st.button("Use selected stock", key="use_nse_stock"):
                st.session_state.stock_symbol_input = selected_stock
                st.rerun()
        else:
            st.info("No matching NSE stock was found in the loaded list.")
    except Exception as error:
        st.warning("The NSE stock directory could not be loaded right now.")
        st.caption(str(error))

symbol_input = st.sidebar.text_input(
    "Enter Stock Symbol (or use the stock browser)",
    key="stock_symbol_input"
)

symbol = validate_symbol(symbol_input)

period_options = {

    "1 Month": "1mo",

    "3 Months": "3mo",

    "6 Months": "6mo",

    "1 Year": "1y",

    "2 Years": "2y"

}

selected_period = st.sidebar.selectbox(
    "Select Time Period",
    list(period_options.keys()),
    index=3
)

period = period_options[selected_period]

st.sidebar.markdown("---")
st.sidebar.markdown(
    '<div class="sidebar-section-label">Workspace navigation</div>',
    unsafe_allow_html=True,
)

# Keep navigation destinations and their existing page-rendering logic intact.
# Button-based navigation removes the radio control entirely.
page_groups = {
    "OVERVIEW": [("Dashboard", "⌂")],
    "MARKET ANALYSIS": [("Stock Analysis", "↗"), ("Stock Comparison", "⇄")],
    "COMPANY INTELLIGENCE": [
        ("Fundamental Analysis", "▤"),
        ("Stock Health Score", "◉"),
        ("Peer Comparison", "▦"),
        ("Financial Trends", "⌁"),
    ],
    "PORTFOLIO": [("Watchlist Intelligence", "☆")],
    "RESEARCH & REPORTS": [
        ("Research Reports", "▧"),
        ("Analysis History", "◷"),
    ],
}
page_options = [page for items in page_groups.values() for page, _ in items]
if "active_page" not in st.session_state or st.session_state.active_page not in page_options:
    st.session_state.active_page = "Dashboard"

for group_name, items in page_groups.items():
    st.sidebar.markdown(
        f'<div class="sidebar-section-label nav-group-label">{group_name}</div>',
        unsafe_allow_html=True,
    )
    for page_name, page_icon in items:
        is_active = st.session_state.active_page == page_name
        if st.sidebar.button(
            f"{page_icon}   {page_name}",
            key=f"nav_{page_name.lower().replace(' ', '_')}",
            type="primary" if is_active else "secondary",
            use_container_width=True,
        ):
            st.session_state.active_page = page_name
            st.rerun()

active_page = st.session_state.active_page





# --------------------------------------------------
# PAGE HEADER AND DASHBOARD HOME
# --------------------------------------------------

page_descriptions = {
    "Dashboard": "A focused overview of your stock research workspace.",
    "Stock Analysis": "Explore historical prices, technical indicators and risk metrics.",
    "Stock Comparison": "Compare historical performance across selected stocks.",
    "Fundamental Analysis": "Review company valuation, profitability and financial position.",
    "Stock Health Score": "Understand the rule-based score and its component breakdown.",
    "Peer Comparison": "Compare companies using consistent financial and risk metrics.",
    "Watchlist Intelligence": "Monitor saved stocks, recent performance and risk.",
    "Financial Trends": "Explore annual financial statements and historical trends.",
    "Research Reports": "Generate a downloadable PDF research report.",
    "Analysis History": "Review and export your previously saved stock analyses.",
}
st.markdown(
    f'<div class="page-heading"><div class="eyebrow">WORKSPACE / {active_page.upper()}</div>'
    f'<h2>{active_page}</h2><p class="section-intro">{page_descriptions[active_page]}</p></div>',
    unsafe_allow_html=True,
)

if active_page == "Dashboard":
    watchlist_overview = get_watchlist()
    history_overview = get_analysis_history()
    watch_count = len(watchlist_overview) if watchlist_overview is not None else 0
    history_count = len(history_overview) if history_overview is not None else 0
    current_symbol = st.session_state.get("analyzed_symbol") or symbol or "Not selected"
    dashboard_cols = st.columns(3)
    dashboard_values = [
        ("WATCHLIST STOCKS", str(watch_count)),
        ("SAVED ANALYSES", str(history_count)),
        ("CURRENT STOCK", current_symbol),
    ]
    for col, (label, value) in zip(dashboard_cols, dashboard_values):
        col.markdown(
            f'<div class="dashboard-card"><div class="dashboard-label">{label}</div>'
            f'<div class="dashboard-value">{value}</div></div>',
            unsafe_allow_html=True,
        )
    st.markdown("### Start researching")
    st.info("Choose a section from Workspace in the sidebar. To analyse a company, select its symbol and time period, then open Stock Analysis and click **Analyze Stock**.")
    quick_cols = st.columns(3)
    quick_cols[0].markdown("**01 · Technical research**  \nPrice history, moving averages, RSI, MACD and volatility.")
    quick_cols[1].markdown("**02 · Company intelligence**  \nFundamentals, health score and financial trends.")
    quick_cols[2].markdown("**03 · Research workflow**  \nPeer comparison, watchlist monitoring and PDF reports.")
    st.caption("Market data is retrieved from Yahoo Finance when a feature is run. The latest available close is not necessarily a live quote.")


if active_page == "Stock Analysis":
    # --------------------------------------------------
    # MAIN ANALYSIS BUTTON
    # --------------------------------------------------

    if "analyzed_symbol" not in st.session_state:

        st.session_state.analyzed_symbol = None


    if st.sidebar.button(
        "↗  Analyze Stock",
        key="analyze_stock_action",
        type="primary",
        use_container_width=True,
    ):

        if symbol is None:

            st.error("Please enter a valid stock symbol.")

        else:

            st.session_state.analyzed_symbol = symbol


    if st.session_state.analyzed_symbol:

        symbol = st.session_state.analyzed_symbol

        with st.spinner("Downloading stock data..."):

            try:

                data = download_stock_data(
                    symbol,
                    period
                )

            except Exception as error:

                data = pd.DataFrame()

                st.error(
                    "Unable to download stock data. "
                    "Check your internet connection and try again."
                )

                st.code(str(error))

        if data.empty:

            st.warning(
                "No data found for this stock. "
                "Check the symbol and try again."
            )

        else:

            data = calculate_indicators(data)
            data = calculate_advanced_indicators(data)

            st.markdown('<div id="stock-analysis"></div>', unsafe_allow_html=True)
            st.subheader(
                f"Stock Analysis: {symbol}"
            )

            # --------------------------------------------------
            # PRICE SUMMARY
            # --------------------------------------------------

            latest_price = float(data["Close"].iloc[-1])

            previous_price = (
                float(data["Close"].iloc[-2])
                if len(data) >= 2
                else latest_price
            )

            daily_change = latest_price - previous_price

            daily_return = (
                daily_change / previous_price * 100
                if previous_price != 0
                else 0
            )

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Latest Closing Price",
                f"₹{latest_price:,.2f}"
            )

            col2.metric(
                "Daily Change",
                f"₹{daily_change:,.2f}",
                f"{daily_return:.2f}%"
            )

            col3.metric(
                "Trading Days",
                len(data)
            )

            st.caption(
                "Prices are historical market data. "
                "The latest available close may not be today's live price."
            )

            # --------------------------------------------------
            # STOCK PRICE CHART
            # --------------------------------------------------

            st.subheader("Historical Stock Price")

            price_fig = go.Figure()

            price_fig.add_trace(
                go.Scatter(
                    x=data.index,
                    y=data["Close"],
                    name="Closing Price",
                    mode="lines"
                )
            )

            price_fig.add_trace(
                go.Scatter(
                    x=data.index,
                    y=data["MA20"],
                    name="20-Day Moving Average",
                    mode="lines"
                )
            )

            price_fig.add_trace(
                go.Scatter(
                    x=data.index,
                    y=data["MA50"],
                    name="50-Day Moving Average",
                    mode="lines"
                )
            )

            price_fig.add_trace(
                go.Scatter(
                    x=data.index,
                    y=data["EMA12"],
                    name="EMA 12",
                    mode="lines"
                )
            )

            price_fig.add_trace(
                go.Scatter(
                    x=data.index,
                    y=data["EMA26"],
                    name="EMA 26",
                    mode="lines"
                )
            )

            price_fig.add_trace(
                go.Scatter(
                    x=data.index,
                    y=data["Bollinger Upper"],
                    name="Bollinger Upper",
                    mode="lines",
                    line=dict(dash="dot")
                )
            )

            price_fig.add_trace(
                go.Scatter(
                    x=data.index,
                    y=data["Bollinger Lower"],
                    name="Bollinger Lower",
                    mode="lines",
                    line=dict(dash="dot")
                )
            )

            price_fig.update_layout(
                xaxis_title="Date",
                yaxis_title="Price",
                template="plotly_dark",
                hovermode="x unified"
            )

            style_plotly_figure(price_fig)


            st.plotly_chart(


                price_fig,
                use_container_width=True
            )

            # --------------------------------------------------
            # TECHNICAL INDICATORS
            # --------------------------------------------------

            st.subheader("Technical Indicators")

            indicator_col1, indicator_col2 = st.columns(2)

            latest_rsi = data["RSI"].iloc[-1]

            if pd.isna(latest_rsi):

                rsi_text = "Not enough data"

            else:

                rsi_text = f"{latest_rsi:.2f}"

            indicator_col1.metric(
                "RSI (14)",
                rsi_text
            )

            latest_macd = data["MACD"].iloc[-1]

            indicator_col2.metric(
                "MACD",
                f"{latest_macd:.2f}"
            )

            st.caption(
                "RSI is a momentum indicator. "
                "Values above 70 are commonly considered overbought, "
                "while values below 30 are commonly considered oversold. "
                "These are not guaranteed trading signals."
            )

            st.subheader("RSI Chart")

            rsi_fig = go.Figure()

            rsi_fig.add_trace(
                go.Scatter(
                    x=data.index,
                    y=data["RSI"],
                    name="RSI",
                    mode="lines"
                )
            )

            rsi_fig.add_hline(
                y=70,
                line_dash="dash"
            )

            rsi_fig.add_hline(
                y=30,
                line_dash="dash"
            )

            rsi_fig.update_layout(
                xaxis_title="Date",
                yaxis_title="RSI",
                template="plotly_dark"
            )

            style_plotly_figure(rsi_fig)


            st.plotly_chart(


                rsi_fig,
                use_container_width=True
            )

            # --------------------------------------------------
            # MACD CHART
            # --------------------------------------------------

            st.subheader("MACD Chart")

            macd_fig = go.Figure()

            macd_fig.add_trace(
                go.Scatter(
                    x=data.index,
                    y=data["MACD"],
                    name="MACD"
                )
            )

            macd_fig.add_trace(
                go.Scatter(
                    x=data.index,
                    y=data["Signal Line"],
                    name="Signal Line"
                )
            )

            macd_fig.update_layout(
                xaxis_title="Date",
                yaxis_title="MACD",
                template="plotly_dark"
            )

            style_plotly_figure(macd_fig)


            st.plotly_chart(


                macd_fig,
                use_container_width=True
            )

            # --------------------------------------------------
            # ADVANCED TECHNICAL INDICATORS
            # --------------------------------------------------

            st.subheader("Advanced Technical Indicators")

            latest_atr = data["ATR14"].iloc[-1]
            latest_stoch_k = data["Stochastic %K"].iloc[-1]
            latest_stoch_d = data["Stochastic %D"].iloc[-1]

            advanced_col1, advanced_col2, advanced_col3 = st.columns(3)

            advanced_col1.metric(
                "ATR (14)",
                f"{latest_atr:.2f}" if pd.notna(latest_atr) else "Not enough data"
            )

            advanced_col2.metric(
                "Stochastic %K",
                f"{latest_stoch_k:.2f}" if pd.notna(latest_stoch_k) else "Not enough data"
            )

            advanced_col3.metric(
                "Stochastic %D",
                f"{latest_stoch_d:.2f}" if pd.notna(latest_stoch_d) else "Not enough data"
            )

            st.caption(
                "ATR estimates historical price range/volatility. "
                "The Stochastic Oscillator compares the latest close with "
                "the recent high-low range. These indicators are educational "
                "and should not be treated as standalone trading signals."
            )

            st.subheader("Stochastic Oscillator")

            stochastic_fig = go.Figure()

            stochastic_fig.add_trace(
                go.Scatter(
                    x=data.index,
                    y=data["Stochastic %K"],
                    name="%K",
                    mode="lines"
                )
            )

            stochastic_fig.add_trace(
                go.Scatter(
                    x=data.index,
                    y=data["Stochastic %D"],
                    name="%D",
                    mode="lines"
                )
            )

            stochastic_fig.add_hline(y=80, line_dash="dash")
            stochastic_fig.add_hline(y=20, line_dash="dash")

            stochastic_fig.update_layout(
                xaxis_title="Date",
                yaxis_title="Stochastic",
                template="plotly_dark",
                yaxis=dict(range=[0, 100])
            )

            style_plotly_figure(stochastic_fig)


            st.plotly_chart(


                stochastic_fig,
                use_container_width=True
            )

            # --------------------------------------------------
            # RISK ANALYSIS
            # --------------------------------------------------

            st.subheader("Risk Analysis")

            returns = data["Close"].pct_change().dropna()

            volatility = (
                returns.std() * np.sqrt(252) * 100
                if len(returns) >= 2
                else 0
            )

            maximum_drawdown = data["Drawdown"].min()

            risk_col1, risk_col2 = st.columns(2)

            risk_col1.metric(
                "Annualized Volatility",
                f"{volatility:.2f}%"
            )

            risk_col2.metric(
                "Maximum Drawdown",
                f"{maximum_drawdown:.2f}%"
            )

            st.caption(
                "Volatility measures historical price variability. "
                "Maximum drawdown measures the largest historical "
                "peak-to-trough decline during the selected period."
            )

            # --------------------------------------------------
            # TRADING VOLUME
            # --------------------------------------------------

            st.subheader("Trading Volume")

            volume_fig = go.Figure()

            volume_fig.add_trace(
                go.Bar(
                    x=data.index,
                    y=data["Volume"],
                    name="Trading Volume"
                )
            )

            volume_fig.update_layout(
                xaxis_title="Date",
                yaxis_title="Volume",
                template="plotly_dark"
            )

            style_plotly_figure(volume_fig)


            st.plotly_chart(


                volume_fig,
                use_container_width=True
            )

            # --------------------------------------------------
            # HISTORICAL DATA
            # --------------------------------------------------

            st.subheader("Historical Data")

            st.dataframe(
                data.tail(30),
                use_container_width=True
            )

            # --------------------------------------------------
            # DOWNLOAD REPORT
            # --------------------------------------------------

            st.subheader("Download Report")

            csv_data = data.to_csv().encode("utf-8")

            st.download_button(
                label="Download Stock Analysis CSV",
                data=csv_data,
                file_name=f"{symbol}_analysis.csv",
                mime="text/csv"
            )

            # --------------------------------------------------
            # SAVE ANALYSIS
            # --------------------------------------------------

            st.subheader("Save Analysis")

            if st.button("Save Analysis to Database"):

                try:

                    save_analysis(
                        symbol,
                        data
                    )

                    st.success(
                        "Analysis saved successfully."
                    )

                except Exception as error:

                    st.error("Unable to save analysis.")

                    st.code(str(error))

            # --------------------------------------------------
            # WATCHLIST
            # --------------------------------------------------

            st.subheader("Watchlist")

            if st.button("Add Current Stock to Watchlist"):

                try:

                    add_to_watchlist(symbol)

                    st.success(
                        f"{symbol} added to watchlist."
                    )

                except Exception as error:

                    st.error("Unable to update watchlist.")

                    st.code(str(error))



if active_page == "Stock Comparison":
    # --------------------------------------------------
    # STOCK COMPARISON
    # --------------------------------------------------

    st.divider()

    st.header("Stock Comparison")

    st.write(
        "Compare the historical performance of multiple stocks."
    )

    comparison_input = st.text_input(
        "Enter stock symbols separated by commas",
        value="RELIANCE.NS, TCS.NS, INFY.NS"
    )

    comparison_symbols = []

    for item in comparison_input.split(","):

        validated = validate_symbol(item)

        if validated and validated not in comparison_symbols:

            comparison_symbols.append(validated)


    comparison_period = st.selectbox(
        "Comparison Period",
        ["3mo", "6mo", "1y", "2y"],
        index=2
    )


    if st.button("Compare Stocks"):

        if len(comparison_symbols) < 2:

            st.warning(
                "Enter at least two valid stock symbols."
            )

        elif len(comparison_symbols) > 10:

            st.warning(
                "Please compare a maximum of 10 stocks at a time."
            )

        else:

            comparison_fig = go.Figure()

            comparison_data = {}

            with st.spinner("Comparing stocks..."):

                for stock in comparison_symbols:

                    try:

                        stock_data = download_stock_data(
                            stock,
                            comparison_period
                        )

                        if stock_data.empty:

                            st.warning(
                                f"No data available for {stock}."
                            )

                            continue

                        close = stock_data["Close"].dropna()

                        if len(close) < 2:

                            st.warning(
                                f"Not enough data for {stock}."
                            )

                            continue

                        normalized = (
                            close / close.iloc[0]
                        ) * 100

                        comparison_data[stock] = normalized

                        comparison_fig.add_trace(
                            go.Scatter(
                                x=normalized.index,
                                y=normalized,
                                name=stock,
                                mode="lines"
                            )
                        )

                    except Exception as error:

                        st.warning(
                            f"Unable to retrieve data for {stock}."
                        )

                        st.code(str(error))

            if comparison_data:

                comparison_fig.update_layout(
                    title="Normalized Stock Performance",
                    xaxis_title="Date",
                    yaxis_title="Performance Index (Starting Value = 100)",
                    template="plotly_dark",
                    hovermode="x unified"
                )

                style_plotly_figure(comparison_fig)


                st.plotly_chart(


                    comparison_fig,
                    use_container_width=True
                )

                comparison_table = pd.DataFrame(
                    comparison_data
                )

                st.subheader("Comparison Data")

                st.dataframe(
                    comparison_table,
                    use_container_width=True
                )

                st.download_button(
                    label="Download Comparison CSV",
                    data=comparison_table.to_csv().encode("utf-8"),
                    file_name="stock_comparison.csv",
                    mime="text/csv"
                )

            else:

                st.warning(
                    "No valid comparison data was downloaded."
                )



if active_page == "Fundamental Analysis":
    # --------------------------------------------------
    # FUNDAMENTAL ANALYSIS
    # --------------------------------------------------

    st.divider()

    st.header("Fundamental Analysis")

    st.write(
        "Review company valuation, profitability, financial health, "
        "growth and market information. Data availability depends on "
        "the stock and the Yahoo Finance data provider."
    )

    fundamental_symbol_input = st.text_input(
        "Company stock symbol for fundamental analysis",
        value=symbol_input,
        key="fundamental_symbol_input"
    )

    fundamental_symbol = validate_symbol(fundamental_symbol_input)

    if st.button("Load Fundamental Analysis"):
        if fundamental_symbol is None:
            st.error("Please enter a valid stock symbol.")
            st.session_state.pop("fundamental_report", None)
            st.session_state.pop("fundamental_report_symbol", None)
        else:
            with st.spinner("Retrieving company fundamental data..."):
                try:
                    report = fetch_fundamental_report(fundamental_symbol)
                    st.session_state.fundamental_report = report
                    st.session_state.fundamental_report_symbol = fundamental_symbol
                except Exception as error:
                    st.session_state.pop("fundamental_report", None)
                    st.session_state.pop("fundamental_report_symbol", None)
                    st.error("Unable to retrieve fundamental data right now.")
                    st.caption("The data provider may be unavailable or may not support this symbol.")
                    st.code(str(error))

    if "fundamental_report" in st.session_state:
        report = st.session_state.fundamental_report
        report_symbol = st.session_state.fundamental_report_symbol

        st.subheader(f"Company Overview: {report_symbol}")

        if report.get("Company Name"):
            st.write(f"**Company:** {report['Company Name']}")

        overview_fields = [
            ("Sector", report.get("Sector")),
            ("Industry", report.get("Industry")),
            ("Exchange", report.get("Exchange")),
            ("Currency", report.get("Currency")),
        ]
              # Display company overview in two rows to prevent text overlap.
        for row_start in range(0, len(overview_fields), 2):
            overview_cols = st.columns(2)

            for column, (label, value) in zip(
                overview_cols,
                overview_fields[row_start:row_start + 2]
            ):
                column.metric(
                    label,
                    value if value not in (None, "") else "Not available"
                )

        if report.get("Business Summary"):
            with st.expander("Business Summary"):
                st.write(report["Business Summary"])

        display_groups = {
            "Valuation Metrics": [
                "Market Capitalization", "Enterprise Value", "Trailing P/E",
                "Forward P/E", "Price to Book", "Price to Sales",
                "PEG Ratio", "Enterprise Value / EBITDA"
            ],
            "Profitability Metrics": [
                "Profit Margin", "Operating Margin", "Gross Margin",
                "Return on Equity", "Return on Assets"
            ],
            "Financial Health": [
                "Debt to Equity", "Current Ratio", "Quick Ratio"
            ],
            "Growth and Market Metrics": [
                "Revenue Growth", "Earnings Growth", "Dividend Yield",
                "Beta", "52-Week High", "52-Week Low"
            ],
        }

        for group_name, metric_names in display_groups.items():
            st.subheader(group_name)
            metric_rows = [
                {"Metric": name, "Value": report.get(name)}
                for name in metric_names
                if report.get(name) is not None
            ]
            if metric_rows:
                st.dataframe(
                    pd.DataFrame(metric_rows),
                    use_container_width=True,
                    hide_index=True
                )
            else:
                st.info(f"No {group_name.lower()} data was provided for this symbol.")

        st.caption(
            "Fundamental metrics are reported by the data provider and may be "
            "delayed, missing, or based on different reporting periods. "
            "They are educational information, not investment recommendations."
        )



if active_page == "Stock Health Score":
    # --------------------------------------------------
    # EXPLAINABLE STOCK HEALTH SCORE
    # --------------------------------------------------

    st.divider()
    st.header("Explainable Stock Health Score")
    st.write(
        "View a transparent educational score based on technical indicators, "
        "company fundamentals, financial health and historical risk."
    )
    st.caption(
        "This is a rule-based research aid, not an AI prediction or an investment recommendation. "
        "Scores depend on the selected historical period and the data supplied by Yahoo Finance."
    )

    score_default_symbol = st.session_state.get("analyzed_symbol") or symbol_input or "RELIANCE.NS"
    score_symbol_input = st.text_input(
        "Stock symbol for health score",
        value=score_default_symbol,
        key="health_score_symbol_input"
    )
    score_symbol = validate_symbol(score_symbol_input)

    if st.button("Calculate Stock Health Score"):
        if score_symbol is None:
            st.error("Please enter a valid stock symbol.")
            st.session_state.pop("stock_health_result", None)
        else:
            with st.spinner("Calculating stock health score..."):
                try:
                    score_prices = download_stock_data(score_symbol, "1y")
                    if score_prices.empty:
                        raise ValueError("No usable historical price data was returned for this symbol.")
                    score_prices = calculate_indicators(score_prices)
                    score_prices = calculate_advanced_indicators(score_prices)
                    score_fundamentals = fetch_fundamental_report(score_symbol)
                    st.session_state.stock_health_result = calculate_stock_health_score(
                        score_prices, score_fundamentals
                    )
                    st.session_state.stock_health_symbol = score_symbol
                except Exception as error:
                    st.session_state.pop("stock_health_result", None)
                    st.session_state.pop("stock_health_symbol", None)
                    st.error("The stock health score could not be calculated for this symbol.")
                    st.caption("Check the symbol and try again. Some providers do not supply all metrics.")
                    st.code(str(error))

    if "stock_health_result" in st.session_state:
        health_result = st.session_state.stock_health_result
        st.subheader(f"Health Score: {st.session_state.stock_health_symbol}")
        score_col1, score_col2, score_col3 = st.columns(3)
        score_col1.metric("Overall Score", f"{health_result['score']:.1f} / 100")
        score_col2.metric("Assessment", health_result["label"])
        score_col3.metric("Data Coverage", f"{health_result['coverage_percent']:.1f}%")
        st.progress(health_result["score"] / 100)
        st.caption(
            f"Usable metrics: {health_result['available_metrics']} of "
            f"{health_result['total_metrics']}. A low coverage percentage means the score "
            "is based on limited provider data."
        )

        component_rows = []
        for component in health_result["components"]:
            component_rows.append({
                "Component": component["name"],
                "Weight": f"{component['weight']}%",
                "Component Score": (
                    f"{component['score']:.1f} / 100" if component["score"] is not None else "Not available"
                ),
                "Metrics Available": (
                    f"{component['available_metrics']} / {component['total_metrics']}"
                ),
            })
        st.subheader("Component Breakdown")
        st.dataframe(pd.DataFrame(component_rows), use_container_width=True, hide_index=True)

        for component in health_result["components"]:
            with st.expander(f"{component['name']} — metric explanations"):
                detail_rows = []
                for metric in component["details"]:
                    value = metric["Value"]
                    if isinstance(value, (int, float, np.number)) and pd.notna(value):
                        value = f"{float(value):.3f}"
                    elif value is None or pd.isna(value):
                        value = "Not available"
                    detail_rows.append({
                        "Metric": metric["Metric"],
                        "Value": value,
                        "Metric Score": (
                            f"{metric['Score']:.0f} / 100" if metric["Score"] is not None else "Not scored"
                        ),
                        "Explanation": metric["Explanation"],
                    })
                st.dataframe(pd.DataFrame(detail_rows), use_container_width=True, hide_index=True)

        with st.expander("How is this score calculated?"):
            st.write(health_result["methodology"])
            st.write(
                "The thresholds are simple educational rules, not universal standards. "
                "Different industries have different financial characteristics; compare companies "
                "within similar sectors and review the underlying metrics before drawing conclusions."
            )



if active_page == "Peer Comparison":
    # --------------------------------------------------
    # PEER COMPARISON SYSTEM
    # --------------------------------------------------

    st.divider()
    st.header("Peer Comparison System")
    st.write(
        "Compare companies using the same health-score methodology and selected "
        "fundamental and risk metrics. For a fairer comparison, choose companies "
        "from the same sector or industry."
    )
    st.caption(
        "Data is retrieved individually from Yahoo Finance. Missing fields are "
        "shown as unavailable; one failed symbol will not stop the other peers loading. "
        "A maximum of 8 stocks can be compared in one run."
    )

    peer_symbols_input = st.text_input(
        "Enter peer stock symbols separated by commas",
        value="TCS.NS, INFY.NS, WIPRO.NS",
        key="peer_symbols_input",
        help="Example: TCS.NS, INFY.NS, WIPRO.NS. Use Yahoo Finance symbols."
    )
    peer_period_label = st.selectbox(
        "Peer comparison historical period",
        ["6 Months", "1 Year", "2 Years"],
        index=1,
        key="peer_period_label"
    )
    peer_period_map = {"6 Months": "6mo", "1 Year": "1y", "2 Years": "2y"}

    if st.button("Compare Peer Companies", key="run_peer_comparison"):
        try:
            peer_table, peer_errors = build_peer_comparison(
                peer_symbols_input,
                peer_period_map[peer_period_label]
            )
            st.session_state.peer_comparison_table = peer_table
            st.session_state.peer_comparison_errors = peer_errors
        except Exception as error:
            st.session_state.pop("peer_comparison_table", None)
            st.session_state.pop("peer_comparison_errors", None)
            st.error("Peer comparison could not be started. Check the symbols and try again.")
            st.caption(str(error))

    if "peer_comparison_table" in st.session_state:
        peer_table = st.session_state.peer_comparison_table
        peer_errors = st.session_state.get("peer_comparison_errors", [])

        if not peer_table.empty:
            st.subheader("Peer Comparison Results")
            st.dataframe(peer_table, use_container_width=True, hide_index=True)

            chart_data = peer_table.set_index("Symbol")[["Health Score"]]
            st.subheader("Stock Health Score Comparison")
            st.bar_chart(chart_data)

            st.download_button(
                label="Download Peer Comparison CSV",
                data=peer_table.to_csv(index=False).encode("utf-8"),
                file_name="peer_comparison.csv",
                mime="text/csv",
                key="download_peer_comparison"
            )
            st.caption(
                "The health score is a rule-based educational measure. It is not a "
                "buy/sell signal. Compare sector and industry labels before interpreting "
                "differences because financial ratios vary across industries."
            )
        else:
            st.warning("No peer data could be loaded. Check the symbols and provider availability.")

        if peer_errors:
            st.subheader("Stocks that could not be compared")
            st.dataframe(pd.DataFrame(peer_errors), use_container_width=True, hide_index=True)



if active_page == "Watchlist Intelligence":
    # --------------------------------------------------
    # WATCHLIST INTELLIGENCE
    # --------------------------------------------------

    st.divider()
    st.header("Watchlist Intelligence")
    st.write(
        "Monitor your saved stocks using recent price performance, momentum, "
        "trend direction and historical risk."
    )
    st.caption(
        "Metrics use historical data from Yahoo Finance and are refreshed when you click "
        "the button. They are descriptive research information, not buy/sell signals."
    )

    watchlist = get_watchlist()

    if watchlist.empty:
        st.info("Your watchlist is empty. Analyze a stock and add it to your watchlist.")
    else:
        watchlist_symbols = watchlist["symbol"].dropna().astype(str).tolist()
        st.write(f"Saved stocks: **{len(watchlist_symbols)}**")

        watch_col1, watch_col2 = st.columns([3, 1])
        with watch_col1:
            watch_period_label = st.selectbox(
                "Watchlist analysis period",
                ["6 Months", "1 Year", "2 Years"],
                index=1,
                key="watchlist_period_label",
            )
        watch_period_map = {"6 Months": "6mo", "1 Year": "1y", "2 Years": "2y"}

        with watch_col2:
            st.write("")
            st.write("")
            refresh_watchlist = st.button(
                "Refresh Watchlist",
                key="refresh_watchlist_intelligence",
                use_container_width=True,
            )

        st.subheader("Saved Stocks")
        st.dataframe(watchlist, use_container_width=True, hide_index=True)

        selected_watchlist_stock = st.selectbox(
            "Select a stock to remove",
            watchlist_symbols,
            key="watchlist_remove_symbol",
        )
        if st.button("Remove from Watchlist", key="remove_watchlist_stock"):
            remove_from_watchlist(selected_watchlist_stock)
            st.session_state.pop("watchlist_intelligence_table", None)
            st.session_state.pop("watchlist_intelligence_errors", None)
            st.success(f"{selected_watchlist_stock} removed from your watchlist.")
            st.rerun()

        if refresh_watchlist:
            with st.spinner("Refreshing price and risk metrics for your watchlist..."):
                try:
                    watch_table, watch_errors = build_watchlist_intelligence(
                        watchlist_symbols,
                        watch_period_map[watch_period_label],
                    )
                    st.session_state.watchlist_intelligence_table = watch_table
                    st.session_state.watchlist_intelligence_errors = watch_errors
                    st.session_state.watchlist_intelligence_period = watch_period_label
                except Exception as error:
                    st.error("Watchlist intelligence could not be refreshed.")
                    st.caption(str(error))

        if "watchlist_intelligence_table" in st.session_state:
            watch_table = st.session_state.watchlist_intelligence_table.copy()
            watch_errors = st.session_state.get("watchlist_intelligence_errors", [])

            if not watch_table.empty:
                st.subheader("Watchlist Performance and Risk")
                st.dataframe(
                    watch_table,
                    use_container_width=True,
                    hide_index=True,
                    column_config={
                        "Latest Close": st.column_config.NumberColumn(format="%.2f"),
                        "Daily Change": st.column_config.NumberColumn(format="%.2f"),
                        "Daily Change (%)": st.column_config.NumberColumn(format="%.2f%%"),
                        "1-Month Return (%)": st.column_config.NumberColumn(format="%.2f%%"),
                        "RSI (14)": st.column_config.NumberColumn(format="%.2f"),
                        "Annualized Volatility (%)": st.column_config.NumberColumn(format="%.2f%%"),
                        "Maximum Drawdown (%)": st.column_config.NumberColumn(format="%.2f%%"),
                    },
                )

                chart_columns = ["1-Month Return (%)"]
                chart_table = watch_table.dropna(subset=chart_columns).set_index("Symbol")[chart_columns]
                if not chart_table.empty:
                    st.subheader("1-Month Return Comparison")
                    st.bar_chart(chart_table)

                st.download_button(
                    "Download Watchlist Intelligence CSV",
                    data=watch_table.to_csv(index=False).encode("utf-8"),
                    file_name="watchlist_intelligence.csv",
                    mime="text/csv",
                    key="download_watchlist_intelligence",
                )
            else:
                st.info("No watchlist price data could be loaded. Check the symbols and try again.")

            if watch_errors:
                st.subheader("Stocks that could not be refreshed")
                st.dataframe(pd.DataFrame(watch_errors), use_container_width=True, hide_index=True)


if active_page == "Analysis History":
    # --------------------------------------------------
    # ANALYSIS HISTORY
    # --------------------------------------------------

    st.divider()

    st.header("Analysis History")

    history = get_analysis_history()

    if history.empty:

        st.info(
            "No saved analyses yet."
        )

    else:

        st.dataframe(
            history,
            use_container_width=True
        )

        st.download_button(
            label="Download Analysis History",
            data=history.to_csv(index=False).encode("utf-8"),
            file_name="analysis_history.csv",
            mime="text/csv"
        )



if active_page == "Financial Trends":
    # --------------------------------------------------
    # FINANCIAL TREND ANALYSIS
    # --------------------------------------------------

    st.divider()
    st.header("Financial Trend Analysis")
    st.write(
        "Review a company's annual revenue, profitability, debt and cash-flow "
        "trends using the financial statements made available by Yahoo Finance."
    )
    st.caption(
        "Annual statement availability varies by company and provider. Missing "
        "figures are shown as unavailable; this section does not estimate missing data."
    )

    trend_symbol_input = st.text_input(
        "Stock symbol for financial trends",
        value=st.session_state.get("analyzed_symbol") or "RELIANCE.NS",
        key="financial_trend_symbol_input",
        help="Examples: RELIANCE.NS, TCS.NS, INFY.NS or AAPL."
    )

    if st.button("Load Financial Trends", key="load_financial_trends"):
        trend_symbol = validate_symbol(trend_symbol_input)
        if trend_symbol is None:
            st.error("Please enter a valid stock symbol.")
            st.session_state.pop("financial_trends_table", None)
            st.session_state.pop("financial_trends_symbol", None)
        else:
            with st.spinner("Retrieving annual financial statements..."):
                try:
                    trend_table = fetch_financial_trends(trend_symbol)
                    st.session_state.financial_trends_table = trend_table
                    st.session_state.financial_trends_symbol = trend_symbol
                except Exception as error:
                    st.session_state.pop("financial_trends_table", None)
                    st.session_state.pop("financial_trends_symbol", None)
                    st.error("Financial trends could not be loaded for this symbol.")
                    st.caption("The provider may not supply annual statements for this company.")
                    st.code(str(error))

    if "financial_trends_table" in st.session_state:
        trend_table = st.session_state.financial_trends_table.copy()
        trend_symbol = st.session_state.financial_trends_symbol
        st.subheader(f"Annual Financial Trends: {trend_symbol}")

        display_columns = [
            "Fiscal Year", "Revenue", "Revenue Growth (%)", "Operating Income",
            "Operating Margin (%)", "Net Income", "Net Income Growth (%)",
            "Net Profit Margin (%)", "Total Debt", "Total Equity", "Debt / Equity",
            "Total Assets", "Operating Cash Flow", "Free Cash Flow"
        ]
        display_columns = [column for column in display_columns if column in trend_table.columns]
        st.dataframe(trend_table[display_columns], use_container_width=True, hide_index=True)

        chart_columns = [column for column in ["Revenue", "Net Income"] if column in trend_table.columns]
        if chart_columns and trend_table[chart_columns].notna().any().any():
            chart_table = trend_table.set_index("Fiscal Year")[chart_columns]
            st.subheader("Revenue and Net Income Trend")
            st.line_chart(chart_table, use_container_width=True)
        else:
            st.info("Revenue and net income chart is unavailable because these figures were not supplied.")

        st.download_button(
            label="Download Financial Trends CSV",
            data=trend_table.to_csv(index=False).encode("utf-8"),
            file_name=f"{trend_symbol}_financial_trends.csv",
            mime="text/csv",
            key="download_financial_trends"
        )
        st.caption(
            "Growth rates are calculated only when the previous period contains a positive, "
            "non-zero value. Fiscal periods may differ between companies. Figures are "
            "provider-reported historical data, not forecasts or investment recommendations."
        )



if active_page == "Research Reports":
    # --------------------------------------------------
    # PDF STOCK RESEARCH REPORT
    # --------------------------------------------------

    st.divider()
    st.header("Download PDF Stock Research Report")
    st.write(
        "Generate a downloadable research report containing the selected stock's "
        "price snapshot, company fundamentals, health score and annual financial trends."
    )
    st.caption(
        "The report includes sections only when their data is successfully available. "
        "Missing values are labelled rather than estimated."
    )

    pdf_symbol_default = (
        st.session_state.get("analyzed_symbol")
        or st.session_state.get("stock_health_symbol")
        or symbol_input
        or "RELIANCE.NS"
    )
    pdf_symbol_input = st.text_input(
        "Stock symbol for PDF report",
        value=pdf_symbol_default,
        key="pdf_report_symbol_input",
    )
    pdf_symbol = validate_symbol(pdf_symbol_input)

    if st.button("Generate PDF Research Report", key="generate_pdf_research_report"):
        if pdf_symbol is None:
            st.error("Please enter a valid stock symbol.")
        else:
            try:
                with st.spinner("Collecting available stock data and creating the PDF report..."):
                    pdf_prices = download_stock_data(pdf_symbol, period)
                    if pdf_prices is None or pdf_prices.empty:
                        raise ValueError("No historical price data was returned for this symbol.")

                    pdf_prices = calculate_indicators(pdf_prices.copy())
                    pdf_prices = calculate_advanced_indicators(pdf_prices)

                    try:
                        pdf_fundamentals = fetch_fundamental_report(pdf_symbol)
                    except Exception:
                        pdf_fundamentals = {}

                    try:
                        pdf_health_prices = download_stock_data(pdf_symbol, "1y")
                        if pdf_health_prices is not None and not pdf_health_prices.empty:
                            pdf_health_prices = calculate_indicators(pdf_health_prices)
                            pdf_health_prices = calculate_advanced_indicators(pdf_health_prices)
                            pdf_health_result = calculate_stock_health_score(
                                pdf_health_prices, pdf_fundamentals
                            )
                        else:
                            pdf_health_result = None
                    except Exception:
                        pdf_health_result = None

                    try:
                        pdf_financial_trends = fetch_financial_trends(pdf_symbol)
                    except Exception:
                        pdf_financial_trends = pd.DataFrame()

                    generated_pdf = create_stock_research_pdf(
                        pdf_symbol,
                        selected_period,
                        prices=pdf_prices,
                        fundamentals=pdf_fundamentals,
                        health_result=pdf_health_result,
                        financial_trends=pdf_financial_trends,
                    )
                    st.session_state.generated_stock_pdf = generated_pdf
                    st.session_state.generated_stock_pdf_symbol = pdf_symbol
            except Exception as error:
                st.session_state.pop("generated_stock_pdf", None)
                st.session_state.pop("generated_stock_pdf_symbol", None)
                st.error("The PDF report could not be generated.")
                st.caption("Check the stock symbol and provider availability, then try again.")
                st.code(str(error))

    if "generated_stock_pdf" in st.session_state:
        st.download_button(
            "Download Stock Research PDF",
            data=st.session_state.generated_stock_pdf,
            file_name=f"{st.session_state.generated_stock_pdf_symbol}_stock_research_report.pdf",
            mime="application/pdf",
            key="download_stock_research_pdf",
        )
        st.success("Your PDF research report is ready.")


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.markdown(
    """
    <div class="app-footer">
      <div><strong>STOCK MARKET INTELLIGENCE</strong><br>
      <span>Academic project · Indian equity research workspace</span></div>
      <div class="app-footer-note">Market data availability depends on the data provider.
      Prices may reflect the latest available close, not a live quote. Educational use only;
      this application does not provide investment advice.</div>
    </div>
    """,
    unsafe_allow_html=True,
)
