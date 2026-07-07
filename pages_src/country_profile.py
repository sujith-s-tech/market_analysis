"""Country Profile page – MySQL: literacy | illiteracy | gdp_schooling"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots


def show():
    st.markdown("""
    <div class='hero-banner'>
        <p class='hero-title'>🌏 Country Profile</p>
        <p class='hero-sub'>Select a country and year to explore all literacy, GDP, and schooling indicators</p>
    </div>
    """, unsafe_allow_html=True)

    df_lit = st.session_state["df_literacy"]    # literacy table
    df_ill = st.session_state["df_illiteracy"]  # illiteracy table
    df_gdp = st.session_state["df_gdp_school"]  # gdp_schooling table

    DARK = "plotly_dark"
    LAYOUT = dict(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                  font_family="Inter", margin=dict(l=10, r=10, t=50, b=10))

    # ── Selectors ──
    all_countries = sorted(
        set(df_lit["country"].dropna()) |
        set(df_ill["country"].dropna()) |
        set(df_gdp["country"].dropna())
    )

    col_c, col_y = st.columns([2, 1])
    with col_c:
        country = st.selectbox("🌍 Select Country", all_countries,
                               index=all_countries.index("India") if "India" in all_countries else 0)
    with col_y:
        yrs = sorted(
            set(df_lit[df_lit["country"] == country]["year"].dropna().astype(int)) |
            set(df_ill[df_ill["country"] == country]["year"].dropna().astype(int)) |
            set(df_gdp[df_gdp["country"] == country]["year"].dropna().astype(int))
        )
        year = st.selectbox("📅 Select Year", yrs[::-1] if yrs else [2020], index=0)

    st.markdown("---")

    # ── Filtered slices ──
    c_lit = df_lit[(df_lit["country"] == country) & (df_lit["year"] == year)]
    c_ill = df_ill[(df_ill["country"] == country) & (df_ill["year"] == year)]
    c_gdp = df_gdp[(df_gdp["country"] == country) & (df_gdp["year"] == year)]

    # ── KPIs ──
    def safe(df, col):
        if not df.empty and col in df.columns and pd.notna(df.iloc[0][col]):
            return df.iloc[0][col]
        return None

    adult_lit  = safe(c_lit, "adult_literacy_rate")
    youth_m    = safe(c_lit, "youth_literacy_rate_male")
    youth_f    = safe(c_lit, "youth_literacy_rate_female")
    gap        = safe(c_lit, "gender_gap")
    gdp_cap    = safe(c_gdp, "gdp_per_capita")
    avg_school = safe(c_gdp, "avg_years_schooling")
    illiteracy = safe(c_ill, "illiteracy_rate")
    region     = safe(c_lit, "owid_region") or safe(c_gdp, "owid_region") or "—"

    def kpi_card(val, label, fmt="{}", suffix="", prefix=""):
        display = f"{prefix}{fmt.format(val)}{suffix}" if val is not None else "N/A"
        st.markdown(f"""<div class='metric-card'>
            <div class='metric-value'>{display}</div>
            <div class='metric-label'>{label}</div>
        </div>""", unsafe_allow_html=True)

    m1, m2, m3, m4, m5 = st.columns(5)
    with m1: kpi_card(adult_lit,  "Adult Literacy",    "{:.1f}", "%")
    with m2: kpi_card(illiteracy, "Illiteracy %",      "{:.1f}", "%")
    with m3: kpi_card(gdp_cap,    "GDP/Capita",        "{:,.0f}", prefix="$")
    with m4: kpi_card(avg_school, "Avg School Years",  "{:.1f}", " yrs")
    with m5:
        st.markdown(f"""<div class='metric-card'>
            <div class='metric-value' style='font-size:1.1rem;'>{region}</div>
            <div class='metric-label'>Region</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── All years data for this country ──
    c_lit_all = df_lit[df_lit["country"] == country].sort_values("year")
    c_ill_all = df_ill[df_ill["country"] == country].sort_values("year")
    c_gdp_all = df_gdp[df_gdp["country"] == country].sort_values("year")

    # ── Trend tabs ──
    st.markdown("<div class='section-header'>📈 Indicators Over Time</div>", unsafe_allow_html=True)
    tab1, tab2, tab3 = st.tabs(["Literacy Rates", "GDP & Schooling", "Illiteracy"])

    with tab1:
        fig = go.Figure()
        if c_lit_all["adult_literacy_rate"].notna().any():
            fig.add_trace(go.Scatter(x=c_lit_all["year"], y=c_lit_all["adult_literacy_rate"],
                                     name="Adult Literacy %", mode="lines+markers",
                                     line=dict(color="#56ccf2", width=2.5)))
        if c_lit_all["youth_literacy_rate_male"].notna().any():
            fig.add_trace(go.Scatter(x=c_lit_all["year"], y=c_lit_all["youth_literacy_rate_male"],
                                     name="Youth Male %", mode="lines+markers",
                                     line=dict(color="#2f80ed", width=2, dash="dot")))
        if c_lit_all["youth_literacy_rate_female"].notna().any():
            fig.add_trace(go.Scatter(x=c_lit_all["year"], y=c_lit_all["youth_literacy_rate_female"],
                                     name="Youth Female %", mode="lines+markers",
                                     line=dict(color="#eb5757", width=2, dash="dot")))
        fig.add_vline(x=year, line_dash="dash", line_color="rgba(255,255,255,0.4)")
        fig.update_layout(title=f"{country} – Literacy Rates Over Time",
                          yaxis_title="Rate (%)", xaxis_title="Year",
                          template=DARK, **LAYOUT, height=380)
        st.plotly_chart(fig, width='stretch')

    with tab2:
        fig = make_subplots(specs=[[{"secondary_y": True}]])
        if c_gdp_all["gdp_per_capita"].notna().any():
            fig.add_trace(go.Scatter(x=c_gdp_all["year"], y=c_gdp_all["gdp_per_capita"],
                                     name="GDP per Capita ($)", mode="lines+markers",
                                     line=dict(color="#f2994a", width=2.5)), secondary_y=False)
        if c_gdp_all["avg_years_schooling"].notna().any():
            fig.add_trace(go.Scatter(x=c_gdp_all["year"], y=c_gdp_all["avg_years_schooling"],
                                     name="Avg Schooling Years", mode="lines+markers",
                                     line=dict(color="#27ae60", width=2.5)), secondary_y=True)
        fig.add_vline(x=year, line_dash="dash", line_color="rgba(255,255,255,0.4)")
        fig.update_yaxes(title_text="GDP per Capita ($)", secondary_y=False)
        fig.update_yaxes(title_text="Avg Schooling Years", secondary_y=True)
        fig.update_layout(title=f"{country} – GDP & Schooling Over Time",
                          template=DARK, **LAYOUT, height=380)
        st.plotly_chart(fig, width='stretch')

    with tab3:
        if c_ill_all["illiteracy_rate"].notna().any():
            fig = px.area(c_ill_all.dropna(subset=["illiteracy_rate"]),
                          x="year", y="illiteracy_rate",
                          title=f"{country} – Illiteracy % Over Time",
                          color_discrete_sequence=["#eb5757"], template=DARK)
            fig.add_vline(x=year, line_dash="dash", line_color="rgba(255,255,255,0.4)")
            fig.update_layout(**LAYOUT, height=380)
            st.plotly_chart(fig, width='stretch')
        else:
            st.info("No illiteracy data available for this country.")

    # ── Regional Comparison ──
    st.markdown("<div class='section-header'>🗺️ Regional Comparison</div>", unsafe_allow_html=True)

    if region != "—":
        reg_data = df_lit[
            (df_lit["owid_region"] == region) &
            (df_lit["year"] == year)
        ].dropna(subset=["adult_literacy_rate"])

        if reg_data.empty:
            # fallback: nearest year
            nearby = df_lit[
                (df_lit["owid_region"] == region) &
                df_lit["adult_literacy_rate"].notna()
            ]["year"].unique()
            if len(nearby):
                ny = nearby[abs(nearby - year).argmin()]
                reg_data = df_lit[
                    (df_lit["owid_region"] == region) &
                    (df_lit["year"] == ny)
                ].dropna(subset=["adult_literacy_rate"])

        if not reg_data.empty:
            reg_sorted = reg_data.sort_values("adult_literacy_rate")
            fig = px.bar(reg_sorted, x="adult_literacy_rate", y="country",
                         orientation="h",
                         title=f"Adult Literacy – {region} Region Comparison",
                         color="adult_literacy_rate", color_continuous_scale="Blues",
                         template=DARK)
            fig.update_traces(marker_color=[
                "#eb5757" if c == country else "#2f80ed"
                for c in reg_sorted["country"]
            ])
            fig.update_layout(**LAYOUT, height=max(300, len(reg_sorted) * 22))
            st.plotly_chart(fig, width='stretch')

    # ── Raw data ──
    with st.expander("🔍 View raw data for this country"):
        st.markdown("**literacy**")
        st.dataframe(c_lit_all.reset_index(drop=True), width='stretch')
        st.markdown("**illiteracy**")
        st.dataframe(c_ill_all.reset_index(drop=True), width='stretch')
        st.markdown("**gdp_schooling**")
        st.dataframe(c_gdp_all.reset_index(drop=True), width='stretch')
