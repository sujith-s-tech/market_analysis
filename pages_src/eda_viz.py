"""EDA Visualizations page – using MySQL tables: literacy | illiteracy | gdp_schooling"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots


def show():
    st.markdown("""
    <div class='hero-banner'>
        <p class='hero-title'>📊 EDA Visualizations</p>
        <p class='hero-sub'>Explore global literacy trends through interactive charts and regional breakdowns</p>
    </div>
    """, unsafe_allow_html=True)

    df_lit = st.session_state["df_literacy"]    # MySQL: literacy table
    df_ill = st.session_state["df_illiteracy"]  # MySQL: illiteracy table
    df_gdp = st.session_state["df_gdp_school"]  # MySQL: gdp_schooling table

    DARK = "plotly_dark"
    LAYOUT = dict(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                  font_family="Inter", margin=dict(l=10, r=10, t=50, b=10))

    tab1, tab2, tab3, tab4 = st.tabs([
        "🌍 Literacy Overview", "📉 Illiteracy Trends",
        "💰 GDP & Schooling",   "⚖️ Gender Gap",
    ])

    # ══════════════════════════════════════════
    # TAB 1 – Literacy Overview
    # ══════════════════════════════════════════
    with tab1:
        d2020 = df_lit[df_lit["year"] == 2020].dropna(subset=["adult_literacy_rate"])

        st.markdown("<div class='section-header'>Adult Literacy Rate Distribution (2020)</div>",
                    unsafe_allow_html=True)
        col1, col2 = st.columns(2)

        with col1:
            fig = px.histogram(d2020, x="adult_literacy_rate", nbins=30,
                               title="Distribution of Adult Literacy (2020)",
                               color_discrete_sequence=["#2f80ed"], template=DARK)
            fig.update_layout(**LAYOUT)
            st.plotly_chart(fig, width='stretch')

        with col2:
            if "owid_region" in d2020.columns:
                region_avg = (d2020.groupby("owid_region")["adult_literacy_rate"]
                              .mean().reset_index()
                              .sort_values("adult_literacy_rate", ascending=True))
                fig = px.bar(region_avg, x="adult_literacy_rate", y="owid_region",
                             orientation="h", title="Avg Adult Literacy by Region (2020)",
                             color="adult_literacy_rate", color_continuous_scale="Blues",
                             template=DARK)
                fig.update_layout(**LAYOUT)
                st.plotly_chart(fig, width='stretch')

        # Choropleth
        st.markdown("<div class='section-header'>World Literacy Map (2020)</div>",
                    unsafe_allow_html=True)
        fig = px.choropleth(d2020, locations="code", color="adult_literacy_rate",
                            hover_name="country", color_continuous_scale="Blues",
                            range_color=[30, 100],
                            title="Adult Literacy Rate by Country (2020)", template=DARK)
        fig.update_layout(**LAYOUT, height=420)
        st.plotly_chart(fig, width='stretch')

        # Top/Bottom 15
        st.markdown("<div class='section-header'>Top 15 & Bottom 15 Countries (2020)</div>",
                    unsafe_allow_html=True)
        top15 = d2020.nlargest(15, "adult_literacy_rate")
        bot15 = d2020.nsmallest(15, "adult_literacy_rate")

        c1, c2 = st.columns(2)
        with c1:
            fig = px.bar(top15.sort_values("adult_literacy_rate"),
                         x="adult_literacy_rate", y="country", orientation="h",
                         title="Top 15 – Highest Literacy",
                         color="adult_literacy_rate", color_continuous_scale="Greens",
                         template=DARK)
            fig.update_layout(**LAYOUT)
            st.plotly_chart(fig, width='stretch')

        with c2:
            fig = px.bar(bot15.sort_values("adult_literacy_rate", ascending=False),
                         x="adult_literacy_rate", y="country", orientation="h",
                         title="Bottom 15 – Lowest Literacy",
                         color="adult_literacy_rate", color_continuous_scale="Reds_r",
                         template=DARK)
            fig.update_layout(**LAYOUT)
            st.plotly_chart(fig, width='stretch')

    # ══════════════════════════════════════════
    # TAB 2 – Illiteracy Trends
    # ══════════════════════════════════════════
    with tab2:
        st.markdown("<div class='section-header'>Global Illiteracy Rate Over Time</div>",
                    unsafe_allow_html=True)
        trend = (df_ill.dropna(subset=["illiteracy_rate"])
                 .groupby("year")["illiteracy_rate"].mean().reset_index())
        fig = px.area(trend, x="year", y="illiteracy_rate",
                      title="Global Average Illiteracy Rate (all years)",
                      color_discrete_sequence=["#eb5757"], template=DARK)
        fig.update_layout(**LAYOUT)
        st.plotly_chart(fig, width='stretch')

        # Multi-country trend
        st.markdown("<div class='section-header'>Country Illiteracy Trend Comparison</div>",
                    unsafe_allow_html=True)
        countries = sorted(df_ill["country"].dropna().unique())
        default_cs = [c for c in ["India", "Nigeria", "Brazil", "China", "Egypt"]
                      if c in countries]
        selected_cs = st.multiselect("Select countries to compare", countries,
                                     default=default_cs[:5])
        if selected_cs:
            sub = df_ill[df_ill["country"].isin(selected_cs)].dropna(subset=["illiteracy_rate"])
            fig = px.line(sub, x="year", y="illiteracy_rate", color="country",
                          title="Illiteracy % Over Time", markers=True, template=DARK)
            fig.update_layout(**LAYOUT)
            st.plotly_chart(fig, width='stretch')

        # Scatter: illiteracy_rate vs literacy_illiteracy_ratio
        st.markdown("<div class='section-header'>Literacy vs Illiteracy Ratio (Latest Year)</div>",
                    unsafe_allow_html=True)
        latest = (df_ill.sort_values("year")
                  .groupby("country").last().reset_index()
                  .dropna(subset=["illiteracy_rate", "literacy_illiteracy_ratio"]))
        fig = px.scatter(latest, x="illiteracy_rate", y="literacy_illiteracy_ratio",
                         hover_name="country", color="illiteracy_level",
                         title="Illiteracy Rate vs Literacy:Illiteracy Ratio (Latest Year)",
                         template=DARK)
        fig.update_layout(**LAYOUT)
        st.plotly_chart(fig, width='stretch')

    # ══════════════════════════════════════════
    # TAB 3 – GDP & Schooling
    # ══════════════════════════════════════════
    with tab3:
        st.markdown("<div class='section-header'>GDP per Capita vs Schooling Years (2020)</div>",
                    unsafe_allow_html=True)
        d = df_gdp[(df_gdp["year"] == 2020)].dropna(
            subset=["gdp_per_capita", "avg_years_schooling"])

        fig = px.scatter(d, x="avg_years_schooling", y="gdp_per_capita",
                         color="owid_region", hover_name="country", size_max=18,
                         title="Schooling Years vs GDP per Capita (2020)",
                         labels={"avg_years_schooling": "Avg Years of Schooling",
                                 "gdp_per_capita": "GDP per Capita (PPP $)"},
                         template=DARK)
        # Manual numpy trendline
        _x = d["avg_years_schooling"].values
        _y = d["gdp_per_capita"].values
        if len(_x) > 2:
            _coef = np.polyfit(_x, _y, 1)
            _xr = np.linspace(_x.min(), _x.max(), 100)
            fig.add_trace(go.Scatter(x=_xr, y=np.polyval(_coef, _xr),
                                     mode="lines", name="Trend",
                                     line=dict(color="white", width=1.5, dash="dash")))
        fig.update_layout(**LAYOUT, height=480)
        st.plotly_chart(fig, width='stretch')

        # Box plot by region
        st.markdown("<div class='section-header'>Schooling Year Distribution by Region</div>",
                    unsafe_allow_html=True)
        d_box = df_gdp.dropna(subset=["avg_years_schooling", "owid_region"])
        fig = px.box(d_box, x="owid_region", y="avg_years_schooling", color="owid_region",
                     title="Average Schooling Years by Region (All Years)", template=DARK)
        fig.update_layout(**LAYOUT)
        st.plotly_chart(fig, width='stretch')

        # Education index over time
        st.markdown("<div class='section-header'>Education Index by Region Over Time</div>",
                    unsafe_allow_html=True)
        ei_trend = (df_gdp.dropna(subset=["education_index", "owid_region"])
                    .groupby(["year", "owid_region"])["education_index"]
                    .mean().reset_index())
        fig = px.line(ei_trend, x="year", y="education_index", color="owid_region",
                      title="Average Education Index by Region Over Time",
                      markers=False, template=DARK)
        fig.update_layout(**LAYOUT)
        st.plotly_chart(fig, width='stretch')

    # ══════════════════════════════════════════
    # TAB 4 – Gender Gap
    # ══════════════════════════════════════════
    with tab4:
        d_gen = df_lit[(df_lit["year"] == 2020)].dropna(
            subset=["youth_literacy_rate_male", "youth_literacy_rate_female"])

        st.markdown("<div class='section-header'>Youth Literacy Gender Gap by Region (2020)</div>",
                    unsafe_allow_html=True)
        if "owid_region" in d_gen.columns:
            reg_gap = d_gen.groupby("owid_region")[
                ["youth_literacy_rate_male", "youth_literacy_rate_female"]].mean().reset_index()
            fig = go.Figure()
            fig.add_bar(x=reg_gap["owid_region"], y=reg_gap["youth_literacy_rate_male"],
                        name="Male", marker_color="#2f80ed")
            fig.add_bar(x=reg_gap["owid_region"], y=reg_gap["youth_literacy_rate_female"],
                        name="Female", marker_color="#eb5757")
            fig.update_layout(barmode="group",
                               title="Youth Literacy: Male vs Female by Region (2020)",
                               template=DARK, **LAYOUT)
            st.plotly_chart(fig, width='stretch')

        # Largest gender gaps (use pre-computed gender_gap column)
        st.markdown("<div class='section-header'>Largest Gender Gaps (2020)</div>",
                    unsafe_allow_html=True)
        top_gap = d_gen.nlargest(20, "gender_gap").sort_values("gender_gap")
        fig = px.bar(top_gap, x="gender_gap", y="country", orientation="h",
                     color="gender_gap", color_continuous_scale="RdBu_r",
                     title="Top 20 – Youth Literacy Gender Gap (Male − Female, 2020)",
                     template=DARK)
        fig.update_layout(**LAYOUT)
        st.plotly_chart(fig, width='stretch')

        # Male vs Female scatter
        st.markdown("<div class='section-header'>Male vs Female Youth Literacy Scatter (2020)</div>",
                    unsafe_allow_html=True)
        fig = px.scatter(d_gen, x="youth_literacy_rate_male", y="youth_literacy_rate_female",
                         color="owid_region" if "owid_region" in d_gen.columns else None,
                         hover_name="country",
                         title="Youth Literacy – Male vs Female (2020)",
                         labels={"youth_literacy_rate_male": "Male Youth Literacy %",
                                 "youth_literacy_rate_female": "Female Youth Literacy %"},
                         template=DARK)
        fig.add_shape(type="line", x0=0, y0=0, x1=100, y1=100,
                      line=dict(color="rgba(255,255,255,0.3)", dash="dash"))
        fig.update_layout(**LAYOUT)
        st.plotly_chart(fig, width='stretch')
