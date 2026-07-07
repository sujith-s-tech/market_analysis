"""Home / Landing page"""

import streamlit as st
import pandas as pd


def show():
    st.markdown("""
    <div class='hero-banner'>
        <p class='hero-title'>🌍 Global Literacy Analysis</p>
        <p class='hero-sub'>Explore literacy rates, illiteracy trends, schooling years & GDP relationships worldwide</p>
    </div>
    """, unsafe_allow_html=True)

    engine = st.session_state["engine"]

    # ── Quick metrics ──
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        cnt = pd.read_sql("SELECT COUNT(DISTINCT country) as n FROM literacy", engine).iloc[0, 0]
        st.markdown(f"""<div class='metric-card'>
            <div class='metric-value'>{cnt}</div>
            <div class='metric-label'>Countries Tracked</div>
        </div>""", unsafe_allow_html=True)

    with col2:
        yr = pd.read_sql("SELECT MAX(year) as n FROM literacy", engine).iloc[0, 0]
        st.markdown(f"""<div class='metric-card'>
            <div class='metric-value'>{yr}</div>
            <div class='metric-label'>Latest Year</div>
        </div>""", unsafe_allow_html=True)

    with col3:
        avg_lit = pd.read_sql(
            "SELECT ROUND(AVG(adult_literacy_rate),1) as n FROM literacy WHERE year=2020",
            engine
        ).iloc[0, 0]
        st.markdown(f"""<div class='metric-card'>
            <div class='metric-value'>{avg_lit}%</div>
            <div class='metric-label'>Avg. Adult Literacy (2020)</div>
        </div>""", unsafe_allow_html=True)

    with col4:
        avg_gdp = pd.read_sql(
            "SELECT ROUND(AVG(gdp_per_capita),0) as n FROM gdp_schooling WHERE year=2020 AND gdp_per_capita IS NOT NULL",
            engine
        ).iloc[0, 0]
        st.markdown(f"""<div class='metric-card'>
            <div class='metric-value'>${avg_gdp:,.0f}</div>
            <div class='metric-label'>Avg. GDP/Capita (2020)</div>
        </div>""", unsafe_allow_html=True)

    # ── Navigation cards ──
    st.markdown("<div class='section-header'>📌 Explore the App</div>", unsafe_allow_html=True)

    c1, c2, c3 = st.columns(3)

    with c1:
        st.markdown("""
        <div class='metric-card' style='text-align:left;'>
            <div style='font-size:2rem;'>🧮</div>
            <div style='font-weight:700; color:#56ccf2; font-size:1.1rem;'>SQL Query Executor</div>
            <div style='color:#89a5b8; font-size:0.85rem; margin-top:0.4rem;'>
                Run any of the 13 pre-built queries or write your own SQL.
                Results displayed as interactive tables and charts.
            </div>
        </div>""", unsafe_allow_html=True)

    with c2:
        st.markdown("""
        <div class='metric-card' style='text-align:left;'>
            <div style='font-size:2rem;'>📊</div>
            <div style='font-weight:700; color:#56ccf2; font-size:1.1rem;'>EDA Visualizations</div>
            <div style='color:#89a5b8; font-size:0.85rem; margin-top:0.4rem;'>
                Interactive Plotly charts covering distributions,
                regional breakdowns, trends, and correlations.
            </div>
        </div>""", unsafe_allow_html=True)

    with c3:
        st.markdown("""
        <div class='metric-card' style='text-align:left;'>
            <div style='font-size:2rem;'>🌏</div>
            <div style='font-weight:700; color:#56ccf2; font-size:1.1rem;'>Country Profile</div>
            <div style='color:#89a5b8; font-size:0.85rem; margin-top:0.4rem;'>
                Select any country and year to view all indicators,
                trends over time, and regional comparisons.
            </div>
        </div>""", unsafe_allow_html=True)

    # ── Data schema ──
    st.markdown("<div class='section-header'>🗄️ Database Schema</div>", unsafe_allow_html=True)

    schema = {
        "literacy": ["country", "code", "year", "adult_literacy_rate",
                     "youth_literacy_rate_male", "youth_literacy_rate_female",
                     "owid_region", "gender_gap", "youth_avg_literacy_rate",
                     "adult_illiteracy_rate", "literacy_level", "decade"],
        "illiteracy": ["country", "code", "year", "illiteracy_rate",
                       "literacy_rate", "literacy_level",
                       "illiteracy_level", "literacy_illiteracy_ratio"],
        "gdp_schooling": ["country", "code", "year", "gdp_per_capita",
                          "owid_region", "literacy_rate", "avg_years_schooling",
                          "population_historical", "decade",
                          "education_index", "gdp_per_capita_per_year_schooling"],
    }

    t1, t2, t3 = st.columns(3)
    for col, (tbl, cols) in zip([t1, t2, t3], schema.items()):
        with col:
            st.markdown(f"**`{tbl}`**")
            for c in cols:
                st.markdown(f"- `{c}`")
