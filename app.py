import streamlit as st
import pandas as pd
import numpy as np
import sqlite3
import os
import plotly.express as px
import plotly.graph_objects as go
from sklearn.ensemble import RandomForestRegressor, GradientBoostingClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score, accuracy_score
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import confusion_matrix
from collections import defaultdict
from contextlib import contextmanager

st.set_page_config(
    page_title="HANDY — Smart Data Warehouse",
    page_icon="🔧",
    layout="wide",
    initial_sidebar_state="collapsed"
)

DB_PATH = "smart_dw.db"

# ─── PALETTE ─────────────────────────────────────────────────────────────────
# Crimson #8B1A3A  |  Cream #F0E8D8  |  Sand #D4BFA0  |  Dark Maroon #4A1020

# ─── CSS ─────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Press+Start+2P&family=VT323:wght@400&family=Roboto+Mono:wght@400;500&display=swap');

/* ── Global reset ── */
html, body, [class*="css"] {
    font-family: 'Roboto Mono', monospace;
    background-color: #F0E8D8 !important;
    color: #4A1020 !important;
}

/* Hide default streamlit header chrome on landing */
header[data-testid="stHeader"] { background: transparent !important; }
.stDeployButton { display: none !important; }

/* ── PIXEL FONT utility ── */
.pixel { font-family: 'Press Start 2P', monospace !important; }
.pixel-sm { font-family: 'Press Start 2P', monospace !important; font-size: 0.6rem !important; }

/* ── LANDING PAGE — full-bleed crimson hero ── */
/* Nav bar */
.handy-nav {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 18px 48px;
    background: rgba(74,16,32,0.7);
    border-bottom: 2px solid rgba(212,191,160,0.15);
    margin: -4rem -4rem 0;
}
.handy-nav-logo {
    font-family: 'Press Start 2P', monospace;
    font-size: 1rem;
    color: #F0E8D8;
    letter-spacing: 0.08em;
}
.handy-nav-links {
    display: flex; gap: 32px;
}
.handy-nav-links a {
    font-family: 'Roboto Mono', monospace;
    font-size: 0.8rem;
    color: #D4BFA0 !important;
    text-decoration: none;
    opacity: 0.85;
    letter-spacing: 0.05em;
}
.handy-nav-links a:hover { opacity: 1; color: #F0E8D8 !important; }

/* Hero two-column split */
.handy-hero {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 80px 60px 70px;
    gap: 48px;
    background: #F0E8D8;
    position: relative;
    overflow: hidden;
    margin: 0 -4rem;
}
/* subtle pixel-grid overlay */
.handy-hero::before {
    content: '';
    position: absolute; inset: 0;
    background-image:
        linear-gradient(rgba(139,26,58,0.06) 1px, transparent 1px),
        linear-gradient(90deg, rgba(139,26,58,0.06) 1px, transparent 1px);
    background-size: 32px 32px;
    pointer-events: none;
}
.handy-hero-left {
    flex: 1; max-width: 560px; position: relative; z-index: 2;
}
.handy-eyebrow {
    display: inline-block;
    font-family: 'Roboto Mono', monospace;
    font-size: 0.7rem;
    color: #8B1A3A;
    background: rgba(139,26,58,0.08);
    border: 1px solid rgba(139,26,58,0.35);
    padding: 5px 14px;
    letter-spacing: 0.14em;
    margin-bottom: 22px;
}
.handy-hero-title {
    font-family: 'Press Start 2P', monospace;
    font-size: clamp(2.6rem, 5vw, 4.2rem);
    color: #8B1A3A;
    text-shadow: 3px 3px 0 #4A1020;
    letter-spacing: 0.04em;
    line-height: 1.3;
    margin: 0 0 14px;
}
.handy-hero-slogan {
    font-family: 'Press Start 2P', monospace;
    font-size: clamp(0.48rem, 1.1vw, 0.7rem);
    color: #4A1020;
    letter-spacing: 0.1em;
    line-height: 2;
    margin-bottom: 20px;
}
.handy-hero-desc {
    font-family: 'Roboto Mono', monospace;
    font-size: 0.9rem;
    color: #4A1020;
    line-height: 1.8;
    margin-bottom: 38px;
    max-width: 460px;
}
.handy-stats {
    display: flex; gap: 18px; flex-wrap: wrap; margin-bottom: 40px;
}
.handy-stat {
    background: #4A1020;
    border: 2px solid #8B1A3A;
    padding: 10px 18px;
}
.handy-stat strong {
    display: block;
    font-family: 'Press Start 2P', monospace;
    font-size: 0.82rem;
    color: #F0E8D8;
    margin-bottom: 3px;
}
.handy-stat span { font-size: 0.68rem; color: #D4BFA0; font-family: 'Roboto Mono', monospace; }
.handy-hero-right {
    flex: 0 0 auto;
    display: flex; align-items: center; justify-content: center;
    position: relative; z-index: 2;
}

/* ── FEATURE CARDS ── */
.feature-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
    gap: 20px;
    margin: 40px 0;
}
.feature-card {
    background: #4A1020;
    border: 3px solid #8B1A3A;
    padding: 24px 20px;
    text-align: center;
    box-shadow: 4px 4px 0 #8B1A3A;
    transition: transform 0.15s;
}
.feature-card:hover { transform: translate(-2px,-2px); box-shadow: 6px 6px 0 #8B1A3A; }
.feature-card .fc-icon { font-size: 2.2rem; display: block; margin-bottom: 12px; }
.feature-card .fc-title {
    font-family: 'Press Start 2P', monospace;
    font-size: 0.6rem;
    color: #D4BFA0;
    letter-spacing: 0.08em;
    margin-bottom: 10px;
    line-height: 1.6;
}
.feature-card .fc-desc {
    font-family: 'Roboto Mono', monospace;
    font-size: 0.72rem;
    color: #F0E8D8;
    line-height: 1.6;
    opacity: 0.85;
}

/* ── STEPS SECTION ── */
.steps-section {
    background: #8B1A3A;
    border: 4px solid #4A1020;
    padding: 36px 32px;
    margin: 32px 0;
}
.steps-title {
    font-family: 'Press Start 2P', monospace;
    font-size: 0.9rem;
    color: #F0E8D8;
    text-align: center;
    margin-bottom: 28px;
    letter-spacing: 0.1em;
}
.step-row {
    display: flex;
    align-items: flex-start;
    gap: 16px;
    margin-bottom: 20px;
}
.step-num {
    font-family: 'Press Start 2P', monospace;
    font-size: 1.2rem;
    color: #D4BFA0;
    min-width: 40px;
    line-height: 1;
    padding-top: 2px;
}
.step-body .step-head {
    font-family: 'Press Start 2P', monospace;
    font-size: 0.6rem;
    color: #F0E8D8;
    margin-bottom: 4px;
    letter-spacing: 0.08em;
}
.step-body .step-desc {
    font-family: 'Roboto Mono', monospace;
    font-size: 0.78rem;
    color: #D4BFA0;
    line-height: 1.5;
}

/* ── TEAM SECTION ── */
.team-section {
    background: #F0E8D8;
    border: 4px solid #4A1020;
    padding: 32px;
    margin: 32px 0;
}
.team-title {
    font-family: 'Press Start 2P', monospace;
    font-size: 0.85rem;
    color: #4A1020;
    text-align: center;
    margin-bottom: 24px;
}
.team-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
    gap: 12px;
}
.team-card {
    background: #4A1020;
    border: 2px solid #8B1A3A;
    padding: 14px 10px;
    text-align: center;
}
.team-card .t-name {
    font-family: 'Press Start 2P', monospace;
    font-size: 0.45rem;
    color: #D4BFA0;
    line-height: 1.8;
    letter-spacing: 0.05em;
}
.team-card .t-topic {
    font-family: 'Roboto Mono', monospace;
    font-size: 0.65rem;
    color: #F0E8D8;
    opacity: 0.7;
    margin-top: 4px;
    line-height: 1.4;
}

/* ── APP TABS ── */
.stTabs [data-baseweb="tab-list"] {
    gap: 4px;
    background: #4A1020;
    padding: 8px 8px 0;
    border-bottom: 4px solid #8B1A3A;
}
.stTabs [data-baseweb="tab"] {
    background: #4A1020;
    border: 2px solid #8B1A3A;
    border-bottom: none;
    border-radius: 0;
    padding: 8px 18px;
    font-family: 'Press Start 2P', monospace;
    font-size: 0.5rem;
    color: #D4BFA0 !important;
    letter-spacing: 0.05em;
}
.stTabs [aria-selected="true"] {
    background: #8B1A3A !important;
    color: #F0E8D8 !important;
    border-color: #D4BFA0 !important;
}

/* ── APP SIDEBAR ── */
[data-testid="stSidebar"] {
    background: #4A1020 !important;
    border-right: 4px solid #8B1A3A;
}
[data-testid="stSidebar"] * { color: #D4BFA0 !important; }
[data-testid="stSidebar"] .stMarkdown h2,
[data-testid="stSidebar"] .stMarkdown h3 {
    font-family: 'Press Start 2P', monospace;
    font-size: 0.65rem;
    color: #F0E8D8 !important;
    letter-spacing: 0.08em;
}

/* ── METRIC CARDS (app) ── */
.metric-card {
    background: #4A1020;
    border: 3px solid #8B1A3A;
    padding: 18px 22px;
    text-align: center;
    box-shadow: 3px 3px 0 #8B1A3A;
}
.metric-card h3 {
    font-family: 'Press Start 2P', monospace;
    font-size: 1.4rem;
    margin: 0;
    color: #D4BFA0;
    line-height: 1.3;
}
.metric-card p { margin: 8px 0 0; color: #F0E8D8; font-size: 0.72rem; opacity: 0.85; }

/* ── RESEARCH TAG ── */
.research-tag {
    display: inline-block;
    background: #8B1A3A;
    color: #F0E8D8 !important;
    border: 2px solid #4A1020;
    padding: 4px 14px;
    font-family: 'Press Start 2P', monospace;
    font-size: 0.45rem;
    letter-spacing: 0.06em;
    margin-bottom: 14px;
}

/* ── BUTTONS ── */
.stButton > button {
    font-family: 'Press Start 2P', monospace !important;
    font-size: 0.6rem !important;
    background: #8B1A3A !important;
    color: #F0E8D8 !important;
    border: 3px solid #4A1020 !important;
    border-radius: 0 !important;
    box-shadow: 3px 3px 0 #4A1020 !important;
    letter-spacing: 0.05em;
    padding: 10px 20px !important;
    transition: transform 0.1s, box-shadow 0.1s !important;
}
.stButton > button:hover {
    transform: translate(2px, 2px) !important;
    box-shadow: 1px 1px 0 #4A1020 !important;
    background: #4A1020 !important;
}

/* ── FILE UPLOADER ── */
[data-testid="stFileUploader"] {
    border: 3px dashed #8B1A3A !important;
    background: #F0E8D8 !important;
    border-radius: 0 !important;
}

/* ── SELECTBOX / DROPDOWN — fix invisible selected text ── */
/* The container */
[data-testid="stSelectbox"] > div > div,
[data-testid="stMultiSelect"] > div > div {
    background: #4A1020 !important;
    border: 2px solid #8B1A3A !important;
    border-radius: 0 !important;
}
/* Selected value text */
[data-testid="stSelectbox"] span,
[data-testid="stSelectbox"] div[class*="ValueContainer"] *,
[data-testid="stMultiSelect"] span,
[data-testid="stMultiSelect"] div[class*="ValueContainer"] * {
    color: #F0E8D8 !important;
    font-family: 'Roboto Mono', monospace !important;
}
/* Placeholder text */
[data-testid="stSelectbox"] [class*="placeholder"],
[data-testid="stMultiSelect"] [class*="placeholder"] {
    color: #D4BFA0 !important;
    opacity: 0.7;
}
/* Dropdown menu panel */
[data-baseweb="popover"] [role="listbox"],
[data-baseweb="select"] [role="listbox"] {
    background: #4A1020 !important;
    border: 2px solid #8B1A3A !important;
}
/* Dropdown options */
[role="option"] {
    background: #4A1020 !important;
    color: #F0E8D8 !important;
    font-family: 'Roboto Mono', monospace !important;
}
[role="option"]:hover,
[role="option"][aria-selected="true"] {
    background: #8B1A3A !important;
    color: #F0E8D8 !important;
}
/* Dropdown arrow icon */
[data-testid="stSelectbox"] svg,
[data-testid="stMultiSelect"] svg {
    fill: #D4BFA0 !important;
}
/* Slider track */
[data-testid="stSlider"] [data-testid="stSliderThumb"] {
    background: #8B1A3A !important;
}
/* Multiselect tags */
[data-baseweb="tag"] {
    background: #8B1A3A !important;
    color: #F0E8D8 !important;
    border-radius: 0 !important;
}

/* ── BACK BUTTON ── */
.back-btn-wrap { margin-bottom: 20px; }

/* ── FOOTER ── */
.handy-footer {
    background: #4A1020;
    border-top: 4px solid #8B1A3A;
    padding: 24px;
    text-align: center;
    margin-top: 48px;
}
.handy-footer span {
    font-family: 'Press Start 2P', monospace;
    font-size: 0.5rem;
    color: #D4BFA0;
    letter-spacing: 0.1em;
}

/* ── DIVIDER ── */
hr { border-color: #8B1A3A !important; border-width: 2px !important; }

/* ── APP HEADERS ── */
.app-section-title {
    font-family: 'Press Start 2P', monospace;
    font-size: 0.8rem;
    color: #4A1020;
    letter-spacing: 0.08em;
    margin: 24px 0 12px;
    padding-left: 8px;
    border-left: 5px solid #8B1A3A;
    line-height: 1.8;
}

/* pixel border for app content area */
.stApp > div > div > div > div.block-container {
    padding-top: 1rem;
}

/* ── SCROLLBAR ── */
::-webkit-scrollbar { width: 8px; }
::-webkit-scrollbar-track { background: #F0E8D8; }
::-webkit-scrollbar-thumb { background: #8B1A3A; }
</style>
""", unsafe_allow_html=True)

# ─── PIXEL ROBOT SVG ─────────────────────────────────────────────────────────
ROBOT_SVG = """
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 160" width="140" height="186" shape-rendering="crispEdges">
  <!-- antenna -->
  <rect x="57" y="2"  width="6"  height="14" fill="#D4BFA0"/>
  <rect x="51" y="14" width="18" height="6"  fill="#D4BFA0"/>
  <!-- head -->
  <rect x="28" y="20" width="64" height="48" fill="#8B1A3A"/>
  <rect x="32" y="24" width="56" height="40" fill="#4A1020"/>
  <!-- eyes -->
  <rect x="38" y="30" width="14" height="14" fill="#D4BFA0"/>
  <rect x="68" y="30" width="14" height="14" fill="#D4BFA0"/>
  <rect x="42" y="34" width="6"  height="6"  fill="#4A1020"/>
  <rect x="72" y="34" width="6"  height="6"  fill="#4A1020"/>
  <!-- eye glow -->
  <rect x="42" y="34" width="4" height="4" fill="#F0E8D8" opacity="0.9"/>
  <rect x="72" y="34" width="4" height="4" fill="#F0E8D8" opacity="0.9"/>
  <!-- mouth -->
  <rect x="40" y="50" width="4"  height="4"  fill="#D4BFA0"/>
  <rect x="44" y="54" width="4"  height="4"  fill="#D4BFA0"/>
  <rect x="48" y="54" width="20" height="4"  fill="#D4BFA0"/>
  <rect x="68" y="54" width="4"  height="4"  fill="#D4BFA0"/>
  <rect x="72" y="50" width="4"  height="4"  fill="#D4BFA0"/>
  <!-- neck -->
  <rect x="52" y="68" width="16" height="8"  fill="#8B1A3A"/>
  <!-- body -->
  <rect x="20" y="76" width="80" height="56" fill="#8B1A3A"/>
  <rect x="24" y="80" width="72" height="48" fill="#4A1020"/>
  <!-- chest panel -->
  <rect x="34" y="88" width="52" height="32" fill="#8B1A3A"/>
  <!-- chest detail: bars -->
  <rect x="38" y="92" width="44" height="4"  fill="#D4BFA0"/>
  <rect x="38" y="100" width="30" height="4" fill="#D4BFA0"/>
  <rect x="38" y="108" width="38" height="4" fill="#D4BFA0"/>
  <!-- wrench icon on chest -->
  <rect x="76" y="98" width="6"  height="4"  fill="#F0E8D8"/>
  <rect x="78" y="94" width="4"  height="6"  fill="#F0E8D8"/>
  <!-- left arm (raised - waving) -->
  <rect x="0"  y="66" width="20" height="14" fill="#8B1A3A"/>
  <rect x="0"  y="56" width="14" height="14" fill="#8B1A3A"/>
  <!-- left hand -->
  <rect x="0"  y="46" width="14" height="12" fill="#D4BFA0"/>
  <rect x="4"  y="40" width="6"  height="8"  fill="#D4BFA0"/>
  <!-- right arm -->
  <rect x="100" y="76" width="20" height="14" fill="#8B1A3A"/>
  <!-- right hand holding gear -->
  <rect x="100" y="88" width="18" height="14" fill="#D4BFA0"/>
  <!-- gear held -->
  <rect x="102" y="86" width="6" height="4"  fill="#F0E8D8"/>
  <rect x="108" y="90" width="4" height="6"  fill="#F0E8D8"/>
  <rect x="102" y="96" width="6" height="4"  fill="#F0E8D8"/>
  <rect x="98"  y="90" width="4" height="6"  fill="#F0E8D8"/>
  <!-- legs -->
  <rect x="30" y="132" width="24" height="28" fill="#8B1A3A"/>
  <rect x="66" y="132" width="24" height="28" fill="#8B1A3A"/>
  <!-- feet -->
  <rect x="26" y="156" width="32" height="6"  fill="#4A1020"/>
  <rect x="62" y="156" width="32" height="6"  fill="#4A1020"/>
  <!-- belt -->
  <rect x="20" y="130" width="80" height="6"  fill="#4A1020"/>
  <rect x="54" y="128" width="12" height="10" fill="#D4BFA0"/>
</svg>
"""

TOOL_ICONS_SVG = """
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 60" width="400" height="60" shape-rendering="crispEdges">
  <!-- wrench -->
  <rect x="10" y="20" width="6"  height="24" fill="#D4BFA0"/>
  <rect x="4"  y="16" width="18" height="8"  fill="#D4BFA0"/>
  <rect x="4"  y="36" width="18" height="8"  fill="#D4BFA0"/>
  <!-- hammer -->
  <rect x="50" y="28" width="6"  height="22" fill="#D4BFA0"/>
  <rect x="44" y="16" width="18" height="14" fill="#D4BFA0"/>
  <!-- gear -->
  <rect x="90"  y="22" width="20" height="20" fill="#D4BFA0"/>
  <rect x="94"  y="14" width="12" height="8"  fill="#D4BFA0"/>
  <rect x="94"  y="42" width="12" height="8"  fill="#D4BFA0"/>
  <rect x="82"  y="26" width="8"  height="12" fill="#D4BFA0"/>
  <rect x="110" y="26" width="8"  height="12" fill="#D4BFA0"/>
  <rect x="94"  y="26" width="12" height="12" fill="#4A1020"/>
  <!-- magnifier -->
  <rect x="140" y="16" width="20" height="20" fill="#D4BFA0"/>
  <rect x="144" y="20" width="12" height="12" fill="#4A1020"/>
  <rect x="158" y="34" width="6"  height="14" fill="#D4BFA0"/>
  <!-- chart bar -->
  <rect x="190" y="38" width="8"  height="14" fill="#D4BFA0"/>
  <rect x="202" y="28" width="8"  height="24" fill="#D4BFA0"/>
  <rect x="214" y="18" width="8"  height="34" fill="#D4BFA0"/>
  <rect x="188" y="50" width="36" height="4"  fill="#D4BFA0"/>
  <!-- database cylinders -->
  <rect x="250" y="20" width="30" height="6"  fill="#D4BFA0"/>
  <rect x="248" y="24" width="34" height="14" fill="#D4BFA0"/>
  <rect x="250" y="36" width="30" height="6"  fill="#D4BFA0"/>
  <rect x="248" y="40" width="34" height="10" fill="#D4BFA0"/>
  <rect x="250" y="48" width="30" height="6"  fill="#D4BFA0"/>
  <rect x="256" y="22" width="18" height="4"  fill="#8B1A3A"/>
  <rect x="256" y="42" width="18" height="4"  fill="#8B1A3A"/>
  <!-- robot head mini -->
  <rect x="310" y="18" width="28" height="24" fill="#D4BFA0"/>
  <rect x="316" y="22" width="6"  height="6"  fill="#4A1020"/>
  <rect x="326" y="22" width="6"  height="6"  fill="#4A1020"/>
  <rect x="316" y="34" width="16" height="4"  fill="#8B1A3A"/>
  <rect x="308" y="28" width="6"  height="8"  fill="#D4BFA0"/>
  <rect x="334" y="28" width="6"  height="8"  fill="#D4BFA0"/>
  <rect x="318" y="42" width="12" height="8"  fill="#D4BFA0"/>
  <!-- sparkle star -->
  <rect x="366" y="24" width="4"  height="4"  fill="#D4BFA0"/>
  <rect x="362" y="28" width="12" height="4"  fill="#D4BFA0"/>
  <rect x="366" y="32" width="4"  height="4"  fill="#D4BFA0"/>
  <rect x="366" y="20" width="4"  height="4"  fill="#D4BFA0"/>
  <rect x="366" y="36" width="4"  height="4"  fill="#D4BFA0"/>
  <rect x="374" y="24" width="4"  height="4"  fill="#D4BFA0"/>
  <rect x="356" y="24" width="4"  height="4"  fill="#D4BFA0"/>
</svg>
"""

# ─── Session state helpers ────────────────────────────────────────────────────
def get_df():
    return st.session_state.get("uploaded_df", None)

def get_conn():
    return sqlite3.connect(DB_PATH)

@contextmanager
def db_conn():
    conn = sqlite3.connect(DB_PATH)
    try:
        yield conn
    finally:
        conn.close()

def dw_exists():
    if not os.path.exists(DB_PATH):
        return False
    with db_conn() as conn:
        tables = pd.read_sql("SELECT name FROM sqlite_master WHERE type='table'", conn)
    return "fact_data" in tables["name"].values

# ─── Smart column detector ────────────────────────────────────────────────────
def detect_columns(df):
    num_cols = df.select_dtypes(include="number").columns.tolist()
    cat_cols = [c for c in df.columns if _is_str_col(df[c])]

    # date col
    date_col = None
    for c in df.columns:
        if any(kw in c.lower() for kw in ["date","time","year","month","period"]):
            try: pd.to_datetime(df[c]); date_col = c; break
            except: pass

    # sales / primary numeric col — keyword match first, else biggest-range numeric
    sales_col = None
    for c in num_cols:
        if any(kw in c.lower() for kw in ["sale","revenue","amount","price","turnover","income","total","value","cost"]):
            sales_col = c; break
    if not sales_col and num_cols:
        # pick the numeric col with the largest range (most informative)
        sales_col = max(num_cols, key=lambda c: df[c].max() - df[c].min())

    # profit / secondary numeric
    profit_col = None
    for c in num_cols:
        if any(kw in c.lower() for kw in ["profit","margin","gain","net","earning","rating","score","discount"]):
            profit_col = c; break
    if not profit_col:
        others = [c for c in num_cols if c != sales_col]
        profit_col = others[0] if others else sales_col

    # category col — keyword match first, else lowest-cardinality string col (most groupable)
    cat_col = None
    for c in cat_cols:
        if any(kw in c.lower() for kw in ["category","type","class","group","segment","region","dept","sub"]):
            cat_col = c; break
    if not cat_col and cat_cols:
        # pick the cat col with fewest unique values — best for grouping
        cat_col = min(cat_cols, key=lambda c: df[c].nunique())

    return {"num_cols": num_cols, "cat_cols": cat_cols, "date_col": date_col,
            "sales_col": sales_col, "profit_col": profit_col, "cat_col": cat_col}

# ─── ETL ─────────────────────────────────────────────────────────────────────
def _is_str_col(series):
    """True for any string-like column regardless of pandas version/dtype."""
    dtype_str = str(series.dtype).lower()
    return dtype_str in ("object", "str", "string") or dtype_str.startswith("string")
    """Strip currency symbols, extract numbers from messy strings. Returns numeric series or None."""
    import re
    cleaned = series.astype(str).str.replace(r'[^\d.\-]', '', regex=True)
    converted = pd.to_numeric(cleaned, errors='coerce')
    # Only accept if >50% values parsed successfully
    if converted.notna().mean() > 0.5:
        return converted
    return None

def _try_extract_rating(series):
    """Extract numeric rating from strings like 'Rated 4.3 out of 5 stars...'"""
    extracted = series.astype(str).str.extract(r'(\d+\.?\d*)\s*out of', expand=False)
    converted = pd.to_numeric(extracted, errors='coerce')
    if converted.notna().mean() > 0.5:
        return converted
    return None

def run_etl(df):
    log = []
    raw_nulls = int(df.isnull().sum().sum())
    raw_shape = df.shape
    log.append(("extract", f"Loaded {raw_shape[0]:,} rows × {raw_shape[1]} columns — {raw_nulls} nulls detected"))

    # ── Smart type inference: rescue numeric columns hidden as strings ──
    str_cols = [c for c in df.columns if _is_str_col(df[c])]
    for c in str_cols:
        sample = df[c].dropna().astype(str)
        if len(sample) == 0:
            continue

        # Skip obviously long-text columns (descriptions, features)
        avg_len = sample.str.len().mean()
        if avg_len > 120:
            log.append(("transform", f"Skipped '{c}' — long text column (avg {avg_len:.0f} chars), kept as-is"))
            continue

        # Work on the FULL column (not dropna sample) to keep index alignment
        full = df[c].astype(str)

        # Try rating-style extraction first ("Rated X out of 5")
        if sample.str.contains(r'out of \d', case=False, na=False).mean() > 0.3:
            extracted = full.str.extract(r'(\d+\.?\d*)\s*out of', expand=False)
            converted = pd.to_numeric(extracted, errors='coerce')
            if converted.notna().mean() > 0.3:
                df[c + "_numeric"] = converted
                log.append(("transform", f"Extracted numeric rating from '{c}' → new column '{c}_numeric'"))
                continue

        # Try stripping currency/punctuation
        has_currency = sample.str.contains(r'[\$£€¥]', na=False).mean() > 0.3
        cleaned = full.str.replace(r'[^\d.\-]', '', regex=True)
        converted = pd.to_numeric(cleaned, errors='coerce')
        if converted.notna().mean() > 0.5:
            prefix = "currency" if has_currency else "numeric"
            df[c] = converted
            log.append(("transform", f"Parsed '{c}' as {prefix} — stripped symbols, converted to float"))

    # ── Fill missing values ──
    for c in df.select_dtypes(include="number").columns:
        n = int(df[c].isnull().sum())
        if n:
            df[c] = df[c].fillna(df[c].median())
            log.append(("transform", f"Filled {n} missing in '{c}' with median ({df[c].median():.2f})"))

    for c in [c for c in df.columns if _is_str_col(df[c])]:
        n = int(df[c].isnull().sum())
        if n:
            mode_val = df[c].mode()
            fill = mode_val[0] if len(mode_val) else "Unknown"
            df[c] = df[c].fillna(fill)
            log.append(("transform", f"Filled {n} missing in '{c}' with mode ('{fill}')"))

    # ── Parse date columns ──
    for c in df.columns:
        if any(kw in c.lower() for kw in ["date","time"]):
            try:
                df[c] = pd.to_datetime(df[c])
                df["_year"] = df[c].dt.year
                df["_month"] = df[c].dt.month
                df["_quarter"] = df[c].dt.quarter
                log.append(("transform", f"Parsed '{c}' → derived Year, Month, Quarter"))
                break
            except: pass

    # ── Drop columns that are pure IDs or single-value (useless for analysis) ──
    str_cols_after = [c for c in df.columns if _is_str_col(df[c])]
    for c in str_cols_after:
        if df[c].nunique() == len(df):  # every row unique = probably an ID/description
            avg_len = df[c].astype(str).str.len().mean()
            if avg_len > 40:  # long unique strings = descriptions, not useful
                df = df.drop(columns=[c])
                log.append(("transform", f"Dropped '{c}' — unique per row and long text (not useful for grouping/ML)"))
        elif df[c].nunique() == 1:
            df = df.drop(columns=[c])
            log.append(("transform", f"Dropped '{c}' — only one unique value (no variance)"))

    clean_nulls = int(df.isnull().sum().sum())
    num_after = len(df.select_dtypes(include="number").columns)
    log.append(("transform", f"Cleaning done — {clean_nulls} nulls remaining, {num_after} numeric columns ready"))

    # ── Load to SQLite ──
    with db_conn() as conn:
        conn.execute("DROP TABLE IF EXISTS fact_data")
        df_load = df.copy()
        for c in df_load.select_dtypes(include=["datetime64[ns]","datetime64[ns, UTC]"]).columns:
            df_load[c] = df_load[c].astype(str)
        df_load.to_sql("fact_data", conn, if_exists="replace", index=False)
        conn.commit()
    log.append(("load", f"Loaded {len(df_load):,} rows × {len(df_load.columns)} columns into SQLite warehouse"))
    log.append(("done", "ETL complete — HANDY warehouse is ready ✓"))
    return log, raw_shape, raw_nulls, clean_nulls, df

# ─── PAGE ROUTING ─────────────────────────────────────────────────────────────
if "page" not in st.session_state:
    st.session_state["page"] = "landing"

def go_to_app():
    st.session_state["page"] = "app"

def go_to_landing():
    st.session_state["page"] = "landing"

# ══════════════════════════════════════════════════════════════════════════════
# LANDING PAGE
# ══════════════════════════════════════════════════════════════════════════════
if st.session_state["page"] == "landing":

    # ── NAV BAR ──
    st.markdown("""
    <div class="handy-nav">
        <div class="handy-nav-logo">🔧 HANDY</div>
        <div class="handy-nav-links">
            <a href="#what-handy-can-do">Features</a>
            <a href="#how-handy-works">How it Works</a>
            <a href="#built-by">Team</a>
            <a href="https://github.com/shfmzhr/handy" target="_blank">GitHub ↗</a>
        </div>
    </div>
    <script>
    // Smooth scroll for nav links
    document.querySelectorAll('.handy-nav-links a[href^="#"]').forEach(a => {
        a.addEventListener('click', e => {
            e.preventDefault();
            const id = a.getAttribute('href').slice(1);
            const el = document.getElementById(id);
            if (el) el.scrollIntoView({behavior: 'smooth'});
        });
    });
    </script>
    """, unsafe_allow_html=True)

    # ── HERO: two-column split ──
    # Build the pixel laptop/toolbox SVG
    LAPTOP_SVG = """
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 260" width="560" height="455" shape-rendering="crispEdges">
  <!-- glow circle behind -->
  <ellipse cx="160" cy="160" rx="130" ry="110" fill="rgba(240,232,216,0.06)"/>

  <!-- ── LAPTOP SCREEN ── -->
  <rect x="30"  y="20"  width="260" height="170" fill="#4A1020"/>
  <rect x="34"  y="24"  width="252" height="162" fill="#4A1020"/>
  <!-- bezel -->
  <rect x="38"  y="28"  width="244" height="154" fill="#2a0a10"/>
  <!-- screen content area -->
  <rect x="46"  y="36"  width="228" height="138" fill="#0d0508"/>

  <!-- pixel data viz on screen -->
  <!-- bar chart bars -->
  <rect x="60"  y="120" width="18" height="42" fill="#8B1A3A"/>
  <rect x="84"  y="100" width="18" height="62" fill="#D4BFA0"/>
  <rect x="108" y="80"  width="18" height="82" fill="#8B1A3A"/>
  <rect x="132" y="110" width="18" height="52" fill="#D4BFA0"/>
  <rect x="156" y="68"  width="18" height="94" fill="#F0E8D8"/>
  <rect x="180" y="90"  width="18" height="72" fill="#8B1A3A"/>
  <rect x="204" y="104" width="18" height="58" fill="#D4BFA0"/>
  <!-- x axis -->
  <rect x="56"  y="162" width="172" height="4"  fill="#D4BFA0" opacity="0.4"/>
  <!-- line chart overlay -->
  <rect x="60"  y="118" width="6"  height="6"  fill="#F0E8D8"/>
  <rect x="66"  y="112" width="18" height="6"  fill="#F0E8D8"/>
  <rect x="84"  y="106" width="6"  height="6"  fill="#F0E8D8"/>
  <rect x="90"  y="100" width="18" height="6"  fill="#F0E8D8"/>
  <rect x="108" y="94"  width="6"  height="6"  fill="#F0E8D8"/>
  <rect x="114" y="100" width="18" height="6"  fill="#F0E8D8"/>
  <rect x="132" y="106" width="6"  height="6"  fill="#F0E8D8"/>
  <rect x="138" y="100" width="18" height="6"  fill="#F0E8D8"/>
  <rect x="156" y="80"  width="6"  height="6"  fill="#F0E8D8"/>
  <!-- metric cards top-right of screen -->
  <rect x="238" y="44"  width="28" height="28" fill="#8B1A3A"/>
  <rect x="240" y="46"  width="24" height="10" fill="#D4BFA0" opacity="0.6"/>
  <rect x="240" y="58"  width="16" height="4"  fill="#F0E8D8" opacity="0.8"/>
  <rect x="240" y="64"  width="10" height="4"  fill="#F0E8D8" opacity="0.5"/>
  <rect x="238" y="76"  width="28" height="28" fill="#4A1020"/>
  <rect x="240" y="78"  width="24" height="10" fill="#8B1A3A" opacity="0.8"/>
  <rect x="240" y="90"  width="14" height="4"  fill="#D4BFA0" opacity="0.7"/>
  <rect x="240" y="96"  width="20" height="4"  fill="#D4BFA0" opacity="0.5"/>
  <!-- screen label -->
  <rect x="46"  y="36"  width="64" height="8"  fill="#4A1020"/>
  <rect x="50"  y="38"  width="8"  height="4"  fill="#8B1A3A"/>
  <rect x="60"  y="38"  width="8"  height="4"  fill="#D4BFA0" opacity="0.5"/>
  <rect x="70"  y="38"  width="8"  height="4"  fill="#D4BFA0" opacity="0.3"/>

  <!-- ── LAPTOP HINGE ── -->
  <rect x="30"  y="188" width="260" height="8"  fill="#8B1A3A"/>
  <rect x="34"  y="190" width="252" height="4"  fill="#4A1020"/>

  <!-- ── LAPTOP BASE ── -->
  <rect x="14"  y="196" width="292" height="24" fill="#4A1020"/>
  <rect x="18"  y="200" width="284" height="16" fill="#8B1A3A"/>
  <!-- trackpad -->
  <rect x="118" y="204" width="84" height="10" fill="#4A1020"/>
  <rect x="120" y="206" width="80" height="6"  fill="#2a0a10"/>
  <!-- keyboard rows -->
  <rect x="30"  y="200" width="84" height="4"  fill="#4A1020" opacity="0.5"/>
  <rect x="202" y="200" width="84" height="4"  fill="#4A1020" opacity="0.5"/>

  <!-- ── FLOATING TOOL ICONS ── -->
  <!-- wrench top-right -->
  <rect x="272" y="10" width="6"  height="18" fill="#D4BFA0" opacity="0.7"/>
  <rect x="268" y="8"  width="14" height="6"  fill="#D4BFA0" opacity="0.7"/>
  <rect x="268" y="22" width="14" height="6"  fill="#D4BFA0" opacity="0.7"/>
  <!-- gear bottom-left -->
  <rect x="6"   y="210" width="16" height="16" fill="#D4BFA0" opacity="0.5"/>
  <rect x="10"  y="206" width="8"  height="6"  fill="#D4BFA0" opacity="0.5"/>
  <rect x="10"  y="224" width="8"  height="6"  fill="#D4BFA0" opacity="0.5"/>
  <rect x="2"   y="213" width="6"  height="8"  fill="#D4BFA0" opacity="0.5"/>
  <rect x="20"  y="213" width="6"  height="8"  fill="#D4BFA0" opacity="0.5"/>
  <!-- sparkle top-left -->
  <rect x="10"  y="30" width="4" height="4" fill="#F0E8D8" opacity="0.4"/>
  <rect x="6"   y="34" width="12" height="4" fill="#F0E8D8" opacity="0.4"/>
  <rect x="10"  y="38" width="4" height="4" fill="#F0E8D8" opacity="0.4"/>
  <!-- small robot face bottom-right -->
  <rect x="284" y="218" width="28" height="24" fill="#D4BFA0" opacity="0.5"/>
  <rect x="288" y="222" width="6"  height="6"  fill="#4A1020" opacity="0.7"/>
  <rect x="298" y="222" width="6"  height="6"  fill="#4A1020" opacity="0.7"/>
  <rect x="288" y="232" width="16" height="4"  fill="#8B1A3A" opacity="0.7"/>
</svg>"""

    left_col, right_col = st.columns([1, 1], gap="large")

    with left_col:
        st.markdown("""
        <div class="handy-hero-left" style="padding:60px 0 40px 20px;">
            <div class="handy-eyebrow">🔧 SMART DATA WAREHOUSE</div>
            <div class="handy-hero-title">HANDY</div>
            <div class="handy-hero-slogan">Because your data deserves a helping hand</div>
            <div class="handy-hero-desc">
                HANDY connects your raw CSV data to a full analytics + ML pipeline —
                auto-cleaning, warehousing, interactive dashboards, machine learning models,
                and statistical profiling, all in one pixel-powered toolkit.
            </div>
        </div>
        """, unsafe_allow_html=True)
        # CTA button (must be real Streamlit widget for routing)
        st.markdown('<div style="padding-left:20px;">', unsafe_allow_html=True)
        if st.button("▶  GET STARTED", type="primary", key="hero_cta"):
            go_to_app()
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

    with right_col:
        st.markdown(f"""
        <div class="handy-hero-right" style="padding:40px 20px 40px 0;display:flex;
             align-items:center;justify-content:center;">
            {LAPTOP_SVG}
        </div>
        """, unsafe_allow_html=True)

    # ── dark band separator ──
    st.markdown('<div style="background:#4A1020;height:4px;margin:0 -4rem;"></div>', unsafe_allow_html=True)
    st.markdown('<div style="background:#F0E8D8;padding:0 0 4px;margin:0 -4rem;"></div>', unsafe_allow_html=True)

    # ── FEATURES ──
    st.markdown("""
    <div style="padding:12px 0 0;">
        <div id="what-handy-can-do" style="font-family:'Press Start 2P',monospace;font-size:0.7rem;color:#4A1020;
                    text-align:center;margin:32px 0 24px;letter-spacing:0.1em;">
            ⚙️ WHAT HANDY CAN DO
        </div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("""
    <div class="feature-grid">
        <div class="feature-card">
            <span class="fc-icon">⚙️</span>
            <div class="fc-title">AI-DRIVEN ETL</div>
            <div class="fc-desc">Auto-detects column types, fills missing values, parses dates, and loads your data into a SQLite warehouse — no config needed.</div>
        </div>
        <div class="feature-card">
            <span class="fc-icon">📊</span>
            <div class="fc-title">OLAP ANALYTICS</div>
            <div class="fc-desc">Interactive KPI cards, multi-dimensional filters, bar charts, pie charts, time trends, and correlation heatmaps.</div>
        </div>
        <div class="feature-card">
            <span class="fc-icon">🤖</span>
            <div class="fc-title">ML PREDICTIONS</div>
            <div class="fc-desc">Random Forest regression + Gradient Boosting classifier trained on your warehouse data. Live prediction form included.</div>
        </div>
        <div class="feature-card">
            <span class="fc-icon">🔬</span>
            <div class="fc-title">DATA PROFILING</div>
            <div class="fc-desc">Auto-generates statistical profiles, distribution charts, outlier detection reports, and downloadable CSV summaries.</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # HOW IT WORKS
    st.markdown("""
    <div class="steps-section">
        <div id="how-handy-works" class="steps-title">🔧 HOW HANDY WORKS</div>
        <div class="step-row">
            <div class="step-num">01</div>
            <div class="step-body">
                <div class="step-head">UPLOAD YOUR CSV</div>
                <div class="step-desc">Drop any structured dataset into HANDY's ETL pipeline. Sales data, survey results, business records — anything goes.</div>
            </div>
        </div>
        <div class="step-row">
            <div class="step-num">02</div>
            <div class="step-body">
                <div class="step-head">RUN THE PIPELINE</div>
                <div class="step-desc">HANDY auto-cleans your data, fills nulls, parses dates, and loads everything into a structured SQLite warehouse.</div>
            </div>
        </div>
        <div class="step-row">
            <div class="step-num">03</div>
            <div class="step-body">
                <div class="step-head">EXPLORE & ANALYSE</div>
                <div class="step-desc">Use the Analytics Dashboard for OLAP-style slicing and dicing with interactive charts and KPI cards.</div>
            </div>
        </div>
        <div class="step-row">
            <div class="step-num">04</div>
            <div class="step-body">
                <div class="step-head">TRAIN ML MODELS</div>
                <div class="step-desc">Pick your target column and features. HANDY trains a regressor and classifier, shows metrics, and lets you predict live.</div>
            </div>
        </div>
        <div class="step-row">
            <div class="step-num">05</div>
            <div class="step-body">
                <div class="step-head">PROFILE YOUR DATA</div>
                <div class="step-desc">Get a full statistical profile — distributions, skewness, outlier detection — and download it as a CSV report.</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # TEAM
    st.markdown("""
    <div class="team-section">
        <div id="built-by" class="team-title">👾 BUILT BY</div>
        <div class="team-grid">
            <div class="team-card">
                <div class="t-name">M. SHAZIL ASIF</div>
                <div class="t-topic">AI-Driven ETL</div>
            </div>
            <div class="team-card">
                <div class="t-name">SHIFA MAZHAR</div>
                <div class="t-topic">Predictive Analytics</div>
            </div>
            <div class="team-card">
                <div class="t-name">NOOR UL HUDA</div>
                <div class="t-topic">ML Query Optimization</div>
            </div>
            <div class="team-card">
                <div class="t-name">M. ISMAIL HAFEEZ</div>
                <div class="t-topic">NLP for DW Querying</div>
            </div>
            <div class="team-card">
                <div class="t-name">M. USMAN SHAHID</div>
                <div class="t-topic">Deep Learning DW Design</div>
            </div>
        </div>
        <div style="text-align:center;margin-top:16px;font-family:'Press Start 2P',monospace;
                    font-size:0.45rem;color:#8B1A3A;letter-spacing:0.1em;">
            University of Management and Technology · Data Warehousing & Business Intelligence
        </div>
    </div>
    """, unsafe_allow_html=True)

    # FOOTER
    st.markdown("""
    <div class="handy-footer">
        <span>🔧 HANDY v1.0 · Because your data deserves a helping hand · UMT 2025</span>
    </div>
    """, unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# APP PAGE
# ══════════════════════════════════════════════════════════════════════════════
else:
    # ─── SIDEBAR ──────────────────────────────────────────────────────────────
    with st.sidebar:
        st.markdown(f"""
        <div style="text-align:center;padding:8px 0 16px;">
            <div style="display:inline-block;transform:scale(0.55);transform-origin:top center;margin-bottom:-30px;">
                {ROBOT_SVG}
            </div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("## 🔧 HANDY")
        st.markdown("**Smart Data Warehouse**")
        st.markdown("*Because your data deserves a helping hand*")
        st.divider()
        st.markdown("**Team**")
        for m in ["Shifa Mazhar","Noor Ul Huda","M. Shazil Asif","M. Ismail Hafeez","M. Usman Shahid"]:
            st.markdown(f"· {m}")
        st.divider()
        st.markdown("**Research topics**")
        for t in ["Predictive Analytics in DW","ML-Based Query Optimization",
                  "Deep Learning for DW Design","NLP for Warehouse Querying","AI-Driven ETL Processes"]:
            st.markdown(f"✅ {t}")
        st.divider()
        st.markdown("**Workflow status**")
        _etl_done = get_df() is not None
        _ml_done  = st.session_state.get("ml_trained", False)
        st.markdown(f"{'✅' if _etl_done else '⬜'} Step 1 — Upload CSV & run ETL")
        st.markdown(f"{'✅' if _etl_done else '🔒'} Step 2 — Analytics Dashboard")
        st.markdown(f"{'✅' if _ml_done  else '🔒'} Step 3 — ML Predictions")
        st.markdown(f"{'✅' if _etl_done else '🔒'} Step 4 — Data Profiling")
        st.divider()
        if get_df() is not None:
            st.success(f"✅ Dataset loaded\n{len(get_df()):,} rows")
        else:
            st.info("📂 Upload a CSV to begin")
        if st.button("🏠 Back to Home"):
            go_to_landing()
            st.rerun()

    # ─── MINI HEADER ──────────────────────────────────────────────────────────
    st.markdown("""
    <div style="background:#4A1020;border-bottom:4px solid #8B1A3A;padding:12px 24px;
                margin:-1rem -1rem 1rem;display:flex;align-items:center;gap:16px;">
        <span style="font-family:'Press Start 2P',monospace;font-size:1.1rem;color:#F0E8D8;">🔧 HANDY</span>
        <span style="font-family:'Roboto Mono',monospace;font-size:0.78rem;color:#D4BFA0;opacity:0.8;">
            · Smart Data Warehouse · Because your data deserves a helping hand
        </span>
    </div>
    """, unsafe_allow_html=True)

    # ─── TABS ─────────────────────────────────────────────────────────────────
    tab1, tab2, tab3, tab4 = st.tabs([
        "⚙️  ETL Pipeline",
        "📊  Analytics",
        "🤖  ML Predictions",
        "🔬  Data Profiling"
    ])

    # ══════════════════════════════════════════════════════════════════════════
    # TAB 1 — ETL
    # ══════════════════════════════════════════════════════════════════════════
    with tab1:
        st.markdown('<span class="research-tag">📄 Research: AI-Driven ETL Processes — Shazil Asif</span>', unsafe_allow_html=True)
        st.markdown('<div class="app-section-title">⚙️ STEP 1 — UPLOAD YOUR CSV & RUN ETL PIPELINE</div>', unsafe_allow_html=True)
        st.markdown("""
        Upload any CSV dataset. HANDY will **auto-detect** data types, fill missing values,
        parse dates, and load everything into a structured **SQLite data warehouse** — ready for analysis and ML.
        """)

        uploaded = st.file_uploader(
            "📂 Drop your CSV here or click to browse",
            type=["csv"],
            help="Any structured CSV dataset works — sales, business, survey data, etc.",
        )

        if uploaded is None and dw_exists() and get_df() is not None:
            st.success("✅ ETL already complete — HANDY warehouse is ready. Re-upload to replace.")
            st.caption("Switch to the other tabs to explore, or upload a new file to rerun.")

        if uploaded:
            try:
                df_raw = pd.read_csv(uploaded)
                st.session_state["uploaded_df_raw"] = df_raw.copy()
                st.success(f"✅ **{uploaded.name}** — {len(df_raw):,} rows × {len(df_raw.columns)} columns")

                st.markdown('<div class="app-section-title">👀 RAW DATA PREVIEW (first 5 rows)</div>', unsafe_allow_html=True)
                st.dataframe(df_raw.head(), use_container_width=True)

                col1, col2 = st.columns(2)
                with col1:
                    st.markdown('<div class="app-section-title">📋 COLUMN TYPES DETECTED</div>', unsafe_allow_html=True)
                    dtype_df = pd.DataFrame({
                        "Column": df_raw.columns,
                        "Type": df_raw.dtypes.astype(str).values,
                        "Nulls": df_raw.isnull().sum().values,
                        "Unique": df_raw.nunique().values
                    })
                    st.dataframe(dtype_df, use_container_width=True, hide_index=True)
                with col2:
                    st.markdown('<div class="app-section-title">⚠️ DATA QUALITY SUMMARY</div>', unsafe_allow_html=True)
                    total_nulls = df_raw.isnull().sum().sum()
                    dup_rows    = df_raw.duplicated().sum()
                    st.metric("Total missing values", total_nulls)
                    st.metric("Duplicate rows", dup_rows)
                    st.metric("Numeric columns", len(df_raw.select_dtypes(include="number").columns))
                    st.metric("Categorical columns", len(df_raw.select_dtypes(include="object").columns))

                st.divider()
                if st.button("▶  Run ETL Pipeline", type="primary", use_container_width=True):
                    with st.spinner("HANDY is working on it…"):
                        log, raw_shape, raw_nulls, clean_nulls, df_clean = run_etl(df_raw.copy())

                    st.session_state["uploaded_df"] = df_clean
                    st.session_state["cols"] = detect_columns(df_clean)
                    st.success("Pipeline completed!")

                    st.markdown('<div class="app-section-title">📋 EXECUTION LOG</div>', unsafe_allow_html=True)
                    icons  = {"extract":"📥","transform":"🔧","load":"💾","done":"✅"}
                    colors = {"extract":"#fef9f0","transform":"#fff8f0","load":"#f0f8f0","done":"#f0f0ff"}
                    for step, msg in log:
                        st.markdown(
                            f'<div style="background:{colors[step]};border:2px solid #8B1A3A;border-radius:0;'
                            f'padding:8px 14px;margin:4px 0;font-family:Roboto Mono,monospace;font-size:0.8rem;">'
                            f'{icons[step]} <b style="text-transform:uppercase;font-size:0.72rem;color:#8B1A3A;">{step}</b> &nbsp;{msg}</div>',
                            unsafe_allow_html=True)

                    c1,c2,c3,c4 = st.columns(4)
                    c1.metric("Rows loaded", f"{raw_shape[0]:,}")
                    c2.metric("Columns", raw_shape[1])
                    c3.metric("Nulls fixed", raw_nulls)
                    c4.metric("Nulls remaining", clean_nulls)

                    st.markdown('<div class="app-section-title">🔍 CLEAN DATA PREVIEW</div>', unsafe_allow_html=True)
                    st.dataframe(df_clean.head(10), use_container_width=True)
                    st.success("🎉 **HANDY warehouse is ready!** Switch to the other tabs to explore, analyse, and model your data.")

            except Exception as e:
                st.error(f"Could not read file: {e}")
        else:
            st.info("💡 **No dataset yet?** Download HANDY's sample data below and upload it to try everything out.")
            rng = np.random.default_rng(42)
            sample_df = pd.DataFrame({
                "Order Date": pd.date_range("2021-01-01", periods=200, freq="3D").astype(str),
                "Category":   (["Technology","Furniture","Office Supplies"] * 67)[:200],
                "Region":     (["West","East","Central","South"] * 50)[:200],
                "Segment":    (["Consumer","Corporate","Home Office"] * 67)[:200],
                "Sales":      rng.uniform(50, 1500, 200).round(2),
                "Profit":     rng.uniform(-100, 400, 200).round(2),
                "Quantity":   rng.integers(1, 10, 200),
                "Discount":   rng.choice([0, 0.1, 0.2, 0.3], 200),
            })
            st.download_button("⬇️ Download sample dataset",
                               data=sample_df.to_csv(index=False),
                               file_name="sample_data.csv", mime="text/csv")

    # ══════════════════════════════════════════════════════════════════════════
    # TAB 2 — ANALYTICS
    # ══════════════════════════════════════════════════════════════════════════
    with tab2:
        st.markdown('<span class="research-tag">📄 Research: Predictive Analytics in DW — Shifa Mazhar</span>', unsafe_allow_html=True)
        st.markdown('<div class="app-section-title">📊 OLAP ANALYTICS DASHBOARD</div>', unsafe_allow_html=True)

        df = get_df()
        if df is None:
            st.info("👆 **Start here:** Go to **ETL Pipeline** tab, upload a CSV, and click **Run ETL Pipeline**.")
            st.stop()

        cols = st.session_state.get("cols", detect_columns(df))
        num_cols = cols["num_cols"]; cat_cols = cols["cat_cols"]

        # ── Robust fallback: if ETL didn't produce numeric cols, encode on the fly ──
        if not num_cols:
            st.warning("⚠️ No numeric columns found. Re-run the ETL Pipeline — HANDY will auto-parse messy columns.")
            st.stop()

        sales_col  = cols["sales_col"]  or num_cols[0]
        profit_col = cols["profit_col"] or (num_cols[1] if len(num_cols) > 1 else num_cols[0])
        group_col  = cols["cat_col"]    or (cat_cols[0] if cat_cols else None)

        # If no cat cols exist at all, create a synthetic one from the lowest-cardinality object col
        if not cat_cols:
            # Try to bin the primary numeric column
            bin_col = sales_col + "_band"
            df[bin_col] = pd.cut(df[sales_col], bins=5).astype(str)
            cat_cols = [bin_col]; group_col = bin_col
            st.info(f"ℹ️ No categorical columns found — HANDY created **{bin_col}** by binning {sales_col} into 5 ranges.")

        with st.expander("⚙️ Column mapping (auto-detected — adjust if needed)", expanded=False):
            ec1, ec2, ec3 = st.columns(3)
            sales_col  = ec1.selectbox("Primary value column",  num_cols,
                                       index=num_cols.index(sales_col) if sales_col in num_cols else 0)
            profit_col = ec2.selectbox("Secondary value column", num_cols,
                                       index=num_cols.index(profit_col) if profit_col in num_cols else min(1,len(num_cols)-1))
            group_col  = ec3.selectbox("Group-by column", cat_cols,
                                       index=cat_cols.index(group_col) if group_col in cat_cols else 0)

        st.markdown('<div class="app-section-title">🎛️ FILTERS</div>', unsafe_allow_html=True)
        filterable_cats = [c for c in cat_cols if df[c].nunique() < 200][:3]
        if filterable_cats:
            f_cols = st.columns(len(filterable_cats))
            filter_vals = {}
            for i, c in enumerate(filterable_cats):
                opts = ["All"] + sorted(df[c].dropna().unique().astype(str).tolist())
                sel = f_cols[i].selectbox(c, opts, key=f"filter_{c}")
                filter_vals[c] = sel
            df_f = df.copy()
            for c, v in filter_vals.items():
                if v != "All":
                    df_f = df_f[df_f[c].astype(str) == v]
        else:
            df_f = df.copy()
            st.caption("No low-cardinality categorical columns available for filtering.")

        st.markdown('<div class="app-section-title">📈 KEY PERFORMANCE INDICATORS</div>', unsafe_allow_html=True)
        k1,k2,k3,k4 = st.columns(4)
        k1.markdown(f'<div class="metric-card"><h3>{df_f[sales_col].sum():,.0f}</h3><p>Total {sales_col}</p></div>', unsafe_allow_html=True)
        if profit_col and profit_col in df_f.columns:
            k2.markdown(f'<div class="metric-card"><h3>{df_f[profit_col].sum():,.0f}</h3><p>Total {profit_col}</p></div>', unsafe_allow_html=True)
            margin = (df_f[profit_col].sum() / df_f[sales_col].sum() * 100) if df_f[sales_col].sum() else 0
            k4.markdown(f'<div class="metric-card"><h3>{margin:.1f}%</h3><p>Margin</p></div>', unsafe_allow_html=True)
        k3.markdown(f'<div class="metric-card"><h3>{len(df_f):,}</h3><p>Records</p></div>', unsafe_allow_html=True)

        st.markdown("---")
        r1,r2 = st.columns(2)
        CRIM = "#8B1A3A"
        with r1:
            grp = df_f.groupby(group_col)[sales_col].sum().sort_values(ascending=False).reset_index()
            fig = px.bar(grp, x=group_col, y=sales_col, title=f"{sales_col} by {group_col}",
                         color=sales_col, color_continuous_scale=[[0,"#D4BFA0"],[1,"#8B1A3A"]])
            fig.update_layout(margin=dict(t=40,b=20), paper_bgcolor="#F0E8D8", plot_bgcolor="#F0E8D8",
                              font_family="Roboto Mono")
            st.plotly_chart(fig, use_container_width=True)
        with r2:
            fig2 = px.pie(grp, values=sales_col, names=group_col,
                          title=f"{sales_col} Distribution by {group_col}",
                          color_discrete_sequence=["#8B1A3A","#4A1020","#D4BFA0","#F0E8D8","#6B1228"])
            fig2.update_layout(margin=dict(t=40,b=20), paper_bgcolor="#F0E8D8", font_family="Roboto Mono")
            st.plotly_chart(fig2, use_container_width=True)

        other_cats = [c for c in cat_cols if c != group_col and df[c].nunique() < 200]
        if other_cats:
            r3,r4 = st.columns(2)
            group2 = other_cats[0]
            with r3:
                if profit_col and profit_col in df_f.columns:
                    grp2 = df_f.groupby(group2)[[sales_col, profit_col]].sum().reset_index()
                    fig3 = px.bar(grp2, x=group2, y=[sales_col, profit_col], barmode="group",
                                  title=f"{sales_col} vs {profit_col} by {group2}",
                                  color_discrete_sequence=["#8B1A3A","#D4BFA0"])
                    fig3.update_layout(margin=dict(t=40,b=20), paper_bgcolor="#F0E8D8", plot_bgcolor="#F0E8D8",
                                       font_family="Roboto Mono")
                    st.plotly_chart(fig3, use_container_width=True)
            with r4:
                fig4 = px.histogram(df_f, x=sales_col, nbins=30, title=f"Distribution of {sales_col}",
                                    color_discrete_sequence=["#8B1A3A"])
                fig4.update_layout(margin=dict(t=40,b=20), paper_bgcolor="#F0E8D8", plot_bgcolor="#F0E8D8",
                                   font_family="Roboto Mono")
                st.plotly_chart(fig4, use_container_width=True)

        if "_year" in df_f.columns and "_month" in df_f.columns:
            st.markdown('<div class="app-section-title">📅 TIME SERIES TREND</div>', unsafe_allow_html=True)
            trend = df_f.groupby(["_year","_month"])[sales_col].sum().reset_index()
            trend["Period"] = trend["_year"].astype(str) + "-" + trend["_month"].astype(str).str.zfill(2)
            trend = trend.sort_values("Period")
            fig5 = px.line(trend, x="Period", y=sales_col, title=f"Monthly {sales_col} Trend",
                           markers=True, color_discrete_sequence=["#8B1A3A"])
            fig5.update_layout(margin=dict(t=40,b=20), xaxis_tickangle=-45,
                               paper_bgcolor="#F0E8D8", plot_bgcolor="#F0E8D8", font_family="Roboto Mono")
            st.plotly_chart(fig5, use_container_width=True)

        if len(num_cols) >= 2:
            st.markdown('<div class="app-section-title">🔗 CORRELATION MATRIX</div>', unsafe_allow_html=True)
            corr = df_f[num_cols].corr()
            fig6 = px.imshow(corr, text_auto=".2f", aspect="auto",
                             color_continuous_scale=[[0,"#4A1020"],[0.5,"#D4BFA0"],[1,"#8B1A3A"]],
                             title="Feature Correlation")
            fig6.update_layout(margin=dict(t=40,b=20), paper_bgcolor="#F0E8D8", font_family="Roboto Mono")
            st.plotly_chart(fig6, use_container_width=True)
            st.caption("📌 Strong correlations between features can improve ML model performance.")

    # ══════════════════════════════════════════════════════════════════════════
    # TAB 3 — ML PREDICTIONS
    # ══════════════════════════════════════════════════════════════════════════
    with tab3:
        st.markdown('<span class="research-tag">📄 Research: Predictive Analytics + ML Query Optimization — Shifa Mazhar & Noor Ul Huda</span>', unsafe_allow_html=True)
        st.markdown('<div class="app-section-title">🤖 MACHINE LEARNING PREDICTIONS</div>', unsafe_allow_html=True)
        st.markdown("The data warehouse is not just storage — **it is a feature store for ML models**.")

        df = get_df()
        if df is None:
            st.info("👆 Go to **ETL Pipeline** tab, upload a CSV, and click **Run ETL Pipeline** first.")
            st.stop()

        cols = st.session_state.get("cols", detect_columns(df))
        num_cols = cols["num_cols"]; cat_cols = cols["cat_cols"]

        if len(num_cols) < 1:
            st.error("Need at least 1 numeric column to train ML models.")
            st.stop()

        st.markdown('<div class="app-section-title">⚙️ MODEL CONFIGURATION</div>', unsafe_allow_html=True)
        mc1, mc2 = st.columns(2)
        target_col = mc1.selectbox("Target column (what to predict)", num_cols,
                                   index=num_cols.index(cols["sales_col"]) if cols["sales_col"] in num_cols else 0)
        feature_options = [c for c in num_cols + cat_cols if c != target_col]
        selected_features = mc2.multiselect("Feature columns", feature_options,
                                            default=feature_options[:min(5,len(feature_options))])

        if not selected_features:
            st.warning("Select at least one feature column.")
            st.stop()

        if st.button("🚀 Train Models", type="primary", use_container_width=True):
            with st.spinner("HANDY is training your models…"):
                df_ml = df[selected_features + [target_col]].dropna().copy()
                encoders = {}
                for c in selected_features:
                    if df_ml[c].dtype == object:
                        enc = LabelEncoder()
                        df_ml[c] = enc.fit_transform(df_ml[c].astype(str))
                        encoders[c] = enc
                X = df_ml[selected_features]; y = df_ml[target_col]
                X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)
                rf = RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1)
                rf.fit(X_tr, y_tr)
                preds = rf.predict(X_te)
                mae = mean_absolute_error(y_te, preds); r2 = r2_score(y_te, preds)
                median_val = y.median()
                y_bin_tr = (y_tr >= median_val).astype(int); y_bin_te = (y_te >= median_val).astype(int)
                gb = GradientBoostingClassifier(n_estimators=100, random_state=42)
                gb.fit(X_tr, y_bin_tr)
                preds_cls = gb.predict(X_te)
                acc = accuracy_score(y_bin_te, preds_cls)

            st.session_state.update({
                "ml_rf": rf, "ml_gb": gb, "ml_encoders": encoders, "ml_le": encoders,
                "ml_median": median_val, "ml_target": target_col, "ml_features": selected_features,
                "ml_trained": True,
                "ml_plot": {
                    "r2": r2, "mae": mae, "acc": acc,
                    "fi_rf": pd.DataFrame({"Feature": selected_features, "Importance": rf.feature_importances_}),
                    "fi_gb": pd.DataFrame({"Feature": selected_features, "Importance": gb.feature_importances_}),
                    "y_te": y_te.reset_index(drop=True), "preds": preds,
                    "preds_cls": preds_cls, "y_bin_te": y_bin_te.reset_index(drop=True),
                }
            })
            st.success("✅ Models trained!")

        if st.session_state.get("ml_trained") and st.session_state.get("ml_plot"):
            p           = st.session_state["ml_plot"]
            r2          = p["r2"];  mae = p["mae"];  acc = p["acc"]
            median_val  = st.session_state["ml_median"]
            target_col_r = st.session_state["ml_target"]
            sel_feat_r  = st.session_state["ml_features"]
            y_te_r      = p["y_te"];  preds_r = p["preds"]
            preds_cls_r = p["preds_cls"];  y_bin_te_r = p["y_bin_te"]

            col_a, col_b = st.columns(2)
            with col_a:
                st.markdown(f'<div class="app-section-title">📈 MODEL A: {target_col_r} REGRESSION</div>', unsafe_allow_html=True)
                st.caption("Random Forest Regressor")
                ma1, ma2 = st.columns(2)
                ma1.metric("R² Score", f"{r2:.3f}"); ma2.metric("Mean Abs Error", f"{mae:.2f}")
                fi = p["fi_rf"].sort_values("Importance", ascending=True)
                fig_fi = px.bar(fi, x="Importance", y="Feature", orientation="h",
                                title="Feature Importance", color="Importance",
                                color_continuous_scale=[[0,"#D4BFA0"],[1,"#8B1A3A"]])
                fig_fi.update_layout(margin=dict(t=40,b=10), height=300,
                                     paper_bgcolor="#F0E8D8", plot_bgcolor="#F0E8D8", font_family="Roboto Mono")
                st.plotly_chart(fig_fi, use_container_width=True)
                fig_ap = px.scatter(x=y_te_r[:300].values, y=preds_r[:300], opacity=0.6,
                                    labels={"x":f"Actual {target_col_r}","y":f"Predicted {target_col_r}"},
                                    title="Actual vs Predicted", color_discrete_sequence=["#8B1A3A"])
                max_v = float(max(y_te_r.max(), preds_r.max()))
                fig_ap.add_shape(type="line", x0=0, x1=max_v, y0=0, y1=max_v, line=dict(color="#4A1020", dash="dash"))
                fig_ap.update_layout(margin=dict(t=40,b=10), height=280,
                                     paper_bgcolor="#F0E8D8", plot_bgcolor="#F0E8D8", font_family="Roboto Mono")
                st.plotly_chart(fig_ap, use_container_width=True)

            with col_b:
                st.markdown(f'<div class="app-section-title">⚠️ MODEL B: HIGH/LOW {target_col_r} CLASSIFIER</div>', unsafe_allow_html=True)
                st.caption(f"Gradient Boosting — above vs below median ({median_val:.2f})")
                st.metric("Classifier Accuracy", f"{acc*100:.1f}%")
                cm = confusion_matrix(y_bin_te_r, preds_cls_r)
                fig_cm = px.imshow(cm, text_auto=True, aspect="auto",
                                   labels=dict(x="Predicted",y="Actual"),
                                   x=[f"Low (<{median_val:.0f})",f"High (≥{median_val:.0f})"],
                                   y=[f"Low (<{median_val:.0f})",f"High (≥{median_val:.0f})"],
                                   color_continuous_scale=[[0,"#F0E8D8"],[1,"#8B1A3A"]], title="Confusion Matrix")
                fig_cm.update_layout(margin=dict(t=40,b=10), height=300,
                                     paper_bgcolor="#F0E8D8", font_family="Roboto Mono")
                st.plotly_chart(fig_cm, use_container_width=True)
                fi2 = p["fi_gb"].sort_values("Importance", ascending=True)
                fig_fi2 = px.bar(fi2, x="Importance", y="Feature", orientation="h",
                                 title="Feature Importance", color="Importance",
                                 color_continuous_scale=[[0,"#D4BFA0"],[1,"#4A1020"]])
                fig_fi2.update_layout(margin=dict(t=40,b=10), height=300,
                                      paper_bgcolor="#F0E8D8", plot_bgcolor="#F0E8D8", font_family="Roboto Mono")
                st.plotly_chart(fig_fi2, use_container_width=True)

        st.divider()
        st.markdown('<div class="app-section-title">🎯 LIVE PREDICTION — ENTER VALUES MANUALLY</div>', unsafe_allow_html=True)

        if not st.session_state.get("ml_trained"):
            st.info("Train the models above first, then come back here to make live predictions.")
        else:
            _rf = st.session_state["ml_rf"]; _gb = st.session_state["ml_gb"]
            _encoders = st.session_state.get("ml_encoders", {})
            _med = st.session_state["ml_median"]; _tgt = st.session_state["ml_target"]
            _features = st.session_state["ml_features"]
            live_inputs = {}
            df_orig = st.session_state.get("uploaded_df_raw")
            pcols = st.columns(min(4, len(_features)))
            for i, feat in enumerate(_features):
                with pcols[i % len(pcols)]:
                    src_col = df_orig[feat] if df_orig is not None and feat in df_orig.columns else df[feat]
                    if src_col.dtype == object:
                        opts = sorted(src_col.dropna().unique().tolist())
                        val  = st.selectbox(feat, opts, key=f"live_{feat}")
                        enc  = _encoders.get(feat)
                        if enc is not None:
                            try:    live_inputs[feat] = int(enc.transform([val])[0])
                            except: live_inputs[feat] = 0
                        else:   live_inputs[feat] = 0
                    else:
                        mn = float(src_col.min()); mx = float(src_col.max()); med = float(src_col.median())
                        val = st.slider(feat, mn, mx, med, key=f"live_{feat}")
                        live_inputs[feat] = val

            if st.button("🔮 Predict", type="primary"):
                row = pd.DataFrame([live_inputs])
                sales_p  = _rf.predict(row)[0]
                cls_p    = _gb.predict(row)[0]
                cls_prob = _gb.predict_proba(row)[0]
                st.session_state["pred_result"] = {
                    "sales_p": sales_p, "cls_p": int(cls_p),
                    "cls_prob": float(max(cls_prob)), "med": float(_med), "tgt": _tgt
                }

            if st.session_state.get("pred_result"):
                res = st.session_state["pred_result"]
                r1p, r2p, r3p = st.columns(3)
                r1p.metric(f"Predicted {res['tgt']}", f"{res['sales_p']:,.2f}")
                r2p.metric("High/Low", f"High ≥{res['med']:.0f}" if res["cls_p"]==1 else f"Low <{res['med']:.0f}")
                r3p.metric("Confidence", f"{res['cls_prob']*100:.1f}%")

    # ══════════════════════════════════════════════════════════════════════════
    # TAB 4 — DATA PROFILING
    # ══════════════════════════════════════════════════════════════════════════
    with tab4:
        st.markdown('<span class="research-tag">📄 Research: Deep Learning for DW Design — Shazil Asif + Ismail Hafeez</span>', unsafe_allow_html=True)
        st.markdown('<div class="app-section-title">🔬 AUTOMATED DATA PROFILING REPORT</div>', unsafe_allow_html=True)
        st.markdown("""
        A key step in intelligent data warehouse design is **automated data profiling** — understanding 
        the statistical structure of your data before modelling.
        """)

        df = get_df()
        if df is None:
            st.info("👆 Go to **ETL Pipeline** tab, upload a CSV, and click **Run ETL Pipeline** first.")
            st.stop()

        cols = st.session_state.get("cols", detect_columns(df))
        num_cols = cols["num_cols"]; cat_cols = cols["cat_cols"]

        st.markdown('<div class="app-section-title">📋 DATASET OVERVIEW</div>', unsafe_allow_html=True)
        o1,o2,o3,o4 = st.columns(4)
        o1.metric("Total rows", f"{len(df):,}")
        o2.metric("Total columns", len(df.columns))
        o3.metric("Numeric columns", len(num_cols))
        o4.metric("Categorical columns", len(cat_cols))
        st.divider()

        if num_cols:
            st.markdown('<div class="app-section-title">🔢 NUMERIC COLUMN PROFILES</div>', unsafe_allow_html=True)
            desc = df[num_cols].describe().T.round(2)
            desc["skewness"] = df[num_cols].skew().round(3)
            desc["nulls"]    = df[num_cols].isnull().sum()
            st.dataframe(desc, use_container_width=True)
            st.markdown("#### Distribution explorer")
            sel_num = st.selectbox("Select a numeric column to inspect", num_cols, key="prof_num")
            dn1, dn2 = st.columns(2)
            with dn1:
                fig_hist = px.histogram(df, x=sel_num, nbins=40, marginal="box",
                                        title=f"Distribution of {sel_num}",
                                        color_discrete_sequence=["#8B1A3A"])
                fig_hist.update_layout(margin=dict(t=40,b=10), paper_bgcolor="#F0E8D8",
                                       plot_bgcolor="#F0E8D8", font_family="Roboto Mono")
                st.plotly_chart(fig_hist, use_container_width=True)
            with dn2:
                if cat_cols:
                    fig_box = px.box(df, x=cat_cols[0], y=sel_num,
                                     title=f"{sel_num} by {cat_cols[0]}", color=cat_cols[0])
                else:
                    fig_box = px.box(df, y=sel_num, title=f"Box plot — {sel_num}",
                                     color_discrete_sequence=["#8B1A3A"])
                fig_box.update_layout(margin=dict(t=40,b=10), paper_bgcolor="#F0E8D8", font_family="Roboto Mono")
                st.plotly_chart(fig_box, use_container_width=True)

        if cat_cols:
            st.divider()
            st.markdown('<div class="app-section-title">🏷️ CATEGORICAL COLUMN PROFILES</div>', unsafe_allow_html=True)
            sel_cat = st.selectbox("Select a categorical column to inspect", cat_cols, key="prof_cat")
            vc = df[sel_cat].value_counts().reset_index(); vc.columns = [sel_cat, "Count"]
            dc1, dc2 = st.columns(2)
            with dc1:
                fig_vc = px.bar(vc.head(20), x=sel_cat, y="Count",
                                title=f"Value counts — {sel_cat}",
                                color="Count", color_continuous_scale=[[0,"#D4BFA0"],[1,"#8B1A3A"]])
                fig_vc.update_layout(margin=dict(t=40,b=20), xaxis_tickangle=-30,
                                     paper_bgcolor="#F0E8D8", plot_bgcolor="#F0E8D8", font_family="Roboto Mono")
                st.plotly_chart(fig_vc, use_container_width=True)
            with dc2:
                st.markdown(f"**Stats for `{sel_cat}`**")
                st.markdown(f"- Unique values: **{df[sel_cat].nunique()}**")
                st.markdown(f"- Most common: **{df[sel_cat].mode()[0]}** ({df[sel_cat].value_counts().iloc[0]} times)")
                st.markdown(f"- Missing values: **{df[sel_cat].isnull().sum()}**")
                st.dataframe(vc.head(10), use_container_width=True, hide_index=True)

        if num_cols:
            st.divider()
            st.markdown('<div class="app-section-title">🚨 OUTLIER DETECTION (IQR METHOD)</div>', unsafe_allow_html=True)
            outlier_report = []
            for c in num_cols:
                Q1, Q3 = df[c].quantile(0.25), df[c].quantile(0.75); IQR = Q3 - Q1
                n_out = ((df[c] < Q1-1.5*IQR) | (df[c] > Q3+1.5*IQR)).sum()
                outlier_report.append({"Column": c, "Q1": round(Q1,2), "Q3": round(Q3,2),
                                       "IQR": round(IQR,2), "Outliers": n_out, "Outlier %": f"{n_out/len(df)*100:.1f}%"})
            st.dataframe(pd.DataFrame(outlier_report), use_container_width=True, hide_index=True)
            st.caption("📌 High outlier % can skew ML training — consider capping or log-transforming.")

        st.divider()
        if num_cols:
            report_df = df[num_cols].describe().T.round(2)
            report_df["skewness"] = df[num_cols].skew().round(3)
            report_df["nulls"]    = df[num_cols].isnull().sum()
            st.download_button("⬇️ Download profiling report as CSV", data=report_df.to_csv(),
                               file_name="handy_profiling_report.csv", mime="text/csv")

    # Footer
    st.markdown("""
    <div class="handy-footer">
        <span>🔧 HANDY — Because your data deserves a helping hand · UMT 2025</span>
    </div>
    """, unsafe_allow_html=True)
