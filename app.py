"""
Global Literacy Analysis – Streamlit Multi-Page App
Connects to MySQL database: market
Tables: literacy | illiteracy | gdp_schooling
"""

import streamlit as st
import pandas as pd
from sqlalchemy import create_engine, text

# ─────────────────────────────────────────────
# Page Config
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="🌍 Global Literacy Analysis",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
# Custom CSS – premium dark theme
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

.hero-banner {
    background: linear-gradient(135deg, #0f2027 0%, #203a43 50%, #2c5364 100%);
    border-radius: 16px; padding: 2.5rem 2rem; margin-bottom: 1.5rem;
    box-shadow: 0 8px 32px rgba(0,0,0,0.4);
}
.hero-title {
    font-size: 2.6rem; font-weight: 800;
    background: linear-gradient(90deg, #56ccf2, #2f80ed);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent; margin: 0;
}
.hero-sub { font-size: 1.05rem; color: #a8c0cc; margin-top: 0.4rem; }

.metric-card {
    background: linear-gradient(145deg, #1a2a3a, #1e3348);
    border: 1px solid rgba(86,204,242,0.2); border-radius: 14px;
    padding: 1.2rem 1.5rem; text-align: center;
    box-shadow: 0 4px 16px rgba(0,0,0,0.3); transition: transform 0.2s ease;
}
.metric-card:hover { transform: translateY(-3px); }
.metric-value { font-size: 2rem; font-weight: 700; color: #56ccf2; }
.metric-label { font-size: 0.82rem; color: #89a5b8; text-transform: uppercase; letter-spacing: 0.08em; }

.section-header {
    font-size: 1.4rem; font-weight: 700; color: #56ccf2;
    border-left: 4px solid #2f80ed; padding-left: 0.8rem; margin: 1.5rem 0 0.8rem;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0d1b2a 0%, #1a2a3a 100%);
    border-right: 1px solid rgba(86,204,242,0.15);
}

.stButton > button {
    background: linear-gradient(135deg, #2f80ed, #56ccf2) !important;
    color: white !important; border: none !important; border-radius: 8px !important;
    font-weight: 600 !important; padding: 0.5rem 1.5rem !important;
    transition: all 0.2s ease !important;
}
.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 6px 20px rgba(86,204,242,0.35) !important;
}
.stTabs [data-baseweb="tab"] { font-weight: 600; color: #89a5b8; }
.stTabs [aria-selected="true"] { color: #56ccf2 !important; border-bottom-color: #56ccf2 !important; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# MySQL Connection  (market database)
# ─────────────────────────────────────────────
DB_CFG = dict(
    username="root",
    password="pass",
    host="localhost",
    port="3306",
    database="market",
)

@st.cache_resource(show_spinner="🔄 Connecting to MySQL database…")
def get_engine():
    url = (
        f"mysql+pymysql://{DB_CFG['username']}:{DB_CFG['password']}"
        f"@{DB_CFG['host']}:{DB_CFG['port']}/{DB_CFG['database']}"
    )
    engine = create_engine(url, pool_pre_ping=True)
    # quick connectivity test
    with engine.connect() as con:
        con.execute(text("SELECT 1"))
    return engine


def read_sql(query, engine):
    """SQLAlchemy 2.x-compatible wrapper: always uses a connection context."""
    with engine.connect() as con:
        return pd.read_sql(text(query), con)


@st.cache_data(show_spinner="📦 Loading tables from MySQL…")
def load_tables(_engine):
    """Load all three MySQL tables. _engine prefix prevents Streamlit from hashing it."""
    df_lit = read_sql("SELECT * FROM literacy",      _engine)
    df_ill = read_sql("SELECT * FROM illiteracy",    _engine)
    df_gdp = read_sql("SELECT * FROM gdp_schooling", _engine)
    return df_lit, df_ill, df_gdp


# ─────────────────────────────────────────────
# Boot: connect & cache in session state
# ─────────────────────────────────────────────
if "db_ready" not in st.session_state:
    try:
        engine = get_engine()
        df_lit, df_ill, df_gdp = load_tables(engine)
        st.session_state["engine"]        = engine
        st.session_state["df_literacy"]   = df_lit
        st.session_state["df_illiteracy"] = df_ill
        st.session_state["df_gdp_school"] = df_gdp
        st.session_state["db_ready"]      = True
    except Exception as e:
        st.error(f"❌ Cannot connect to MySQL: {e}")
        st.info("Check that MySQL is running and credentials in app.py are correct.")
        st.stop()

# ─────────────────────────────────────────────
# Sidebar Navigation
# ─────────────────────────────────────────────
st.sidebar.markdown("""
<div style='text-align:center; padding: 1rem 0;'>
    <span style='font-size:2.5rem;'>📚</span>
    <p style='color:#56ccf2; font-weight:700; font-size:1.1rem; margin:0.3rem 0 0;'>Global Literacy</p>
    <p style='color:#89a5b8; font-size:0.78rem; margin:0;'>Analysis Dashboard</p>
</div>
<hr style='border-color:rgba(86,204,242,0.2);'>
""", unsafe_allow_html=True)

PAGES = {
    "🏠 Home":               "home",
    "🧮 SQL Query Executor": "sql",
    "📊 EDA Visualizations": "eda",
    "🌏 Country Profile":    "profile",
}

page = st.sidebar.radio("Navigate to", list(PAGES.keys()), label_visibility="collapsed")

st.sidebar.markdown("""
<hr style='border-color:rgba(86,204,242,0.2);'>
<div style='color:#89a5b8; font-size:0.75rem; padding:0.5rem 0;'>
<b style='color:#56ccf2;'>🗄️ MySQL: market</b><br>
• <code>literacy</code><br>
• <code>illiteracy</code><br>
• <code>gdp_schooling</code>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# Page Router
# ─────────────────────────────────────────────
selected = PAGES[page]

if selected == "home":
    from pages_src.home import show
elif selected == "sql":
    from pages_src.sql_executor import show
elif selected == "eda":
    from pages_src.eda_viz import show
elif selected == "profile":
    from pages_src.country_profile import show

show()
