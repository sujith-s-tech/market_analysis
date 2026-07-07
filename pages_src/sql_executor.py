"""SQL Query Executor – all 13 queries using MySQL tables:
   literacy | illiteracy | gdp_schooling
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# ─────────────────────────────────────────────
# literacy columns:
#   country, code, year, adult_literacy_rate,
#   youth_literacy_rate_male, youth_literacy_rate_female,
#   owid_region, gender_gap, youth_avg_literacy_rate,
#   adult_illiteracy_rate, literacy_level, decade
#
# illiteracy columns:
#   country, code, year, illiteracy_rate, literacy_rate,
#   literacy_level, illiteracy_level, literacy_illiteracy_ratio
#
# gdp_schooling columns:
#   country, code, year, gdp_per_capita, owid_region,
#   literacy_rate, avg_years_schooling, population_historical,
#   decade, education_index, gdp_per_capita_per_year_schooling
# ─────────────────────────────────────────────

QUERIES = {
    "Q1 – Top 5 countries highest adult literacy (2020)": {
        "sql": """
SELECT country, ROUND(adult_literacy_rate, 2) AS adult_literacy_rate
FROM   literacy
WHERE  year = 2020
ORDER  BY adult_literacy_rate DESC
LIMIT  5;
""",
        "chart": "bar", "x": "country", "y": "adult_literacy_rate",
        "title": "Top 5 Countries – Adult Literacy Rate (2020)", "color": "country",
        "section": "literacy",
    },
    "Q2 – Countries where female youth literacy < 80%": {
        "sql": """
SELECT country, year,
       ROUND(youth_literacy_rate_female, 2) AS youth_literacy_rate_female,
       owid_region
FROM   literacy
WHERE  youth_literacy_rate_female < 80
ORDER  BY youth_literacy_rate_female;
""",
        "chart": "scatter", "x": "youth_literacy_rate_female", "y": "country",
        "title": "Countries with Female Youth Literacy < 80%", "color": "owid_region",
        "section": "literacy",
    },
    "Q3 – Avg adult literacy per continent (2020)": {
        "sql": """
SELECT owid_region AS continent,
       ROUND(AVG(adult_literacy_rate), 2) AS avg_adult_literacy
FROM   literacy
WHERE  year = 2020
GROUP  BY owid_region
ORDER  BY avg_adult_literacy DESC;
""",
        "chart": "bar", "x": "continent", "y": "avg_adult_literacy",
        "title": "Average Adult Literacy by Continent (2020)", "color": "continent",
        "section": "literacy",
    },
    "Q4 – Countries with illiteracy % > 20% in 2000": {
        "sql": """
SELECT country, ROUND(illiteracy_rate, 2) AS illiteracy_rate
FROM   illiteracy
WHERE  year = 2000
  AND  illiteracy_rate > 20
ORDER  BY illiteracy_rate DESC;
""",
        "chart": "bar", "x": "country", "y": "illiteracy_rate",
        "title": "Illiteracy % > 20% in Year 2000", "color": "illiteracy_rate",
        "section": "illiteracy",
    },
    "Q5 – Trend of illiteracy % for India (2000–2020)": {
        "sql": """
SELECT year, ROUND(illiteracy_rate, 2) AS illiteracy_rate
FROM   illiteracy
WHERE  country = 'India'
  AND  year BETWEEN 2000 AND 2020
ORDER  BY year;
""",
        "chart": "line", "x": "year", "y": "illiteracy_rate",
        "title": "India – Illiteracy % Trend (2000–2020)", "color": None,
        "section": "illiteracy",
    },
    "Q6 – Top 10 countries largest illiterate population (latest year)": {
        "sql": """
SELECT country, year,
       ROUND(illiteracy_rate * population_historical / 100, 0) AS illiterate_population
FROM   gdp_schooling g
JOIN   illiteracy    i USING (country, year)
WHERE  (country, year) IN (
    SELECT country, MAX(year) FROM illiteracy GROUP BY country
)
ORDER  BY illiterate_population DESC
LIMIT  10;
""",
        "chart": "bar", "x": "country", "y": "illiterate_population",
        "title": "Top 10 Countries – Illiterate Population (Latest Year)", "color": "country",
        "section": "illiteracy",
    },
    "Q7 – avg_years_schooling > 7 AND gdp_per_capita < 5000": {
        "sql": """
SELECT country, year,
       ROUND(avg_years_schooling, 2) AS avg_years_schooling,
       ROUND(gdp_per_capita, 0)      AS gdp_per_capita,
       owid_region
FROM   gdp_schooling
WHERE  avg_years_schooling > 7
  AND  gdp_per_capita < 5000
ORDER  BY gdp_per_capita DESC;
""",
        "chart": "scatter", "x": "avg_years_schooling", "y": "gdp_per_capita",
        "title": "High Schooling but Low GDP (schooling > 7, GDP < $5000)", "color": "owid_region",
        "section": "gdp_schooling",
    },
    "Q8 – Rank countries by GDP per schooling year (2020)": {
        "sql": """
SELECT country,
       ROUND(gdp_per_capita, 0)                       AS gdp_per_capita,
       ROUND(avg_years_schooling, 2)                   AS avg_years_schooling,
       ROUND(gdp_per_capita_per_year_schooling, 0)     AS gdp_per_schooling_year,
       RANK() OVER (ORDER BY gdp_per_capita_per_year_schooling DESC) AS rnk
FROM   gdp_schooling
WHERE  year = 2020
ORDER  BY rnk
LIMIT  20;
""",
        "chart": "bar", "x": "country", "y": "gdp_per_schooling_year",
        "title": "Countries Ranked by GDP per Schooling Year (2020) – Top 20",
        "color": "gdp_per_schooling_year",
        "section": "gdp_schooling",
    },
    "Q9 – Global average schooling years per year": {
        "sql": """
SELECT year, ROUND(AVG(avg_years_schooling), 3) AS global_avg_schooling
FROM   gdp_schooling
WHERE  year >= 1950
GROUP  BY year
ORDER  BY year;
""",
        "chart": "line", "x": "year", "y": "global_avg_schooling",
        "title": "Global Average Schooling Years Over Time", "color": None,
        "section": "gdp_schooling",
    },
    "Q10 – Join: Top 10 high GDP but low schooling (2020)": {
        "sql": """
SELECT country,
       ROUND(gdp_per_capita, 0)      AS gdp_per_capita,
       ROUND(avg_years_schooling, 2) AS avg_years_schooling,
       owid_region
FROM   gdp_schooling
WHERE  year = 2020
  AND  avg_years_schooling < 6
ORDER  BY gdp_per_capita DESC
LIMIT  10;
""",
        "chart": "scatter", "x": "avg_years_schooling", "y": "gdp_per_capita",
        "title": "High GDP but Low Schooling Years (< 6) in 2020", "color": "owid_region",
        "section": "join",
    },
    "Q11 – Join: High illiterate pop despite high schooling": {
        "sql": """
SELECT i.country, i.year,
       ROUND(i.illiteracy_rate * g.population_historical / 100, 0) AS illiterate_population,
       ROUND(g.avg_years_schooling, 2) AS avg_years_schooling
FROM   illiteracy    i
JOIN   gdp_schooling g ON i.country = g.country AND i.year = g.year
WHERE  g.avg_years_schooling > 10
  AND  (i.illiteracy_rate * g.population_historical / 100) > 1000000
ORDER  BY illiterate_population DESC
LIMIT  20;
""",
        "chart": "bar", "x": "country", "y": "illiterate_population",
        "title": "High Illiterate Population Despite > 10 Avg Schooling Years",
        "color": "avg_years_schooling",
        "section": "join",
    },
    "Q12 – Join: Literacy & GDP growth for India (last 20 years)": {
        "sql": """
SELECT l.year,
       ROUND(l.adult_literacy_rate, 2) AS adult_literacy_rate,
       ROUND(g.gdp_per_capita, 0)       AS gdp_per_capita
FROM   literacy      l
JOIN   gdp_schooling g ON l.country = g.country AND l.year = g.year
WHERE  l.country = 'India'
ORDER  BY l.year
LIMIT  20;
""",
        "chart": "dual_line", "x": "year",
        "y1": "adult_literacy_rate", "y2": "gdp_per_capita",
        "title": "India – Literacy Rate vs GDP per Capita (last 20 years)",
        "section": "join",
    },
    "Q13 – Join: Youth literacy gender gap (GDP > $30k, 2020)": {
        "sql": """
SELECT l.country,
       ROUND(l.youth_literacy_rate_male,   2) AS youth_lit_male,
       ROUND(l.youth_literacy_rate_female, 2) AS youth_lit_female,
       ROUND(l.gender_gap, 2)                 AS gender_gap,
       ROUND(g.gdp_per_capita, 0)             AS gdp_per_capita
FROM   literacy      l
JOIN   gdp_schooling g ON l.country = g.country AND l.year = g.year
WHERE  l.year = 2020
  AND  g.gdp_per_capita > 30000
ORDER  BY gender_gap DESC;
""",
        "chart": "bar", "x": "country", "y": "gender_gap",
        "title": "Youth Literacy Gender Gap – Countries with GDP > $30k (2020)",
        "color": "gender_gap",
        "section": "join",
    },
}

SECTION_COLORS = {
    "literacy":    "#2f80ed",
    "illiteracy":  "#eb5757",
    "gdp_schooling": "#27ae60",
    "join":        "#9b51e0",
}
SECTION_LABELS = {
    "literacy":    "📘 literacy",
    "illiteracy":  "📕 illiteracy",
    "gdp_schooling": "📗 gdp_schooling",
    "join":        "🔗 Join Queries",
}


def _render_chart(df, meta):
    chart_type = meta.get("chart")
    try:
        LAYOUT = dict(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                      font_family="Inter", margin=dict(l=10, r=10, t=50, b=10))

        if chart_type == "bar":
            color_col = meta.get("color")
            color_arg = color_col if color_col and color_col in df.columns else None
            fig = px.bar(df, x=meta["x"], y=meta["y"], color=color_arg,
                         title=meta["title"], template="plotly_dark",
                         color_continuous_scale="Blues" if color_arg and df[color_arg].dtype in ["float64","int64"] else None)
            fig.update_layout(**LAYOUT)

        elif chart_type == "line":
            fig = px.line(df, x=meta["x"], y=meta["y"], title=meta["title"],
                          template="plotly_dark", markers=True, line_shape="spline")
            fig.update_traces(line_color="#56ccf2", marker_color="#2f80ed")
            fig.update_layout(**LAYOUT)

        elif chart_type == "scatter":
            color_col = meta.get("color")
            color_arg = color_col if color_col and color_col in df.columns else None
            fig = px.scatter(df, x=meta["x"], y=meta["y"], color=color_arg,
                             title=meta["title"], template="plotly_dark",
                             hover_name="country" if "country" in df.columns else None)
            fig.update_layout(**LAYOUT)

        elif chart_type == "dual_line":
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=df[meta["x"]], y=df[meta["y1"]],
                                     name="Adult Literacy Rate (%)", mode="lines+markers",
                                     line=dict(color="#56ccf2", width=2.5)))
            fig.add_trace(go.Scatter(x=df[meta["x"]], y=df[meta["y2"]],
                                     name="GDP per Capita ($)", mode="lines+markers",
                                     yaxis="y2", line=dict(color="#f2994a", width=2.5)))
            fig.update_layout(title=meta["title"], template="plotly_dark",
                               yaxis=dict(title="Literacy Rate (%)"),
                               yaxis2=dict(title="GDP per Capita ($)", overlaying="y", side="right"),
                               legend=dict(orientation="h", y=-0.15), **LAYOUT)
        else:
            return

        st.plotly_chart(fig, width='stretch')

    except Exception as e:
        st.warning(f"⚠️ Chart could not be rendered: {e}")


def show():
    st.markdown("""
    <div class='hero-banner'>
        <p class='hero-title'>🧮 SQL Query Executor</p>
        <p class='hero-sub'>Run pre-built or custom SQL queries against the MySQL <b>market</b> database</p>
    </div>
    """, unsafe_allow_html=True)

    engine = st.session_state["engine"]

    tab1, tab2 = st.tabs(["📋 Pre-built Queries (13)", "✏️ Custom SQL"])

    # ── Pre-built ──
    with tab1:
        col_sel, col_run = st.columns([3, 1])
        with col_sel:
            selected_q = st.selectbox("Choose a query", list(QUERIES.keys()))
        with col_run:
            st.markdown("<br>", unsafe_allow_html=True)
            run_btn = st.button("▶ Run Query", key="run_prebuilt")

        meta = QUERIES[selected_q]
        sec_color = SECTION_COLORS.get(meta["section"], "#56ccf2")

        st.markdown(f"""
        <div style='background:rgba(0,0,0,0.25); border-left:4px solid {sec_color};
                    border-radius:8px; padding:0.8rem 1rem; margin:0.5rem 0;'>
            <span style='color:{sec_color}; font-size:0.8rem; font-weight:600;'>
                {SECTION_LABELS.get(meta["section"],"")}</span>
        </div>""", unsafe_allow_html=True)

        st.code(meta["sql"].strip(), language="sql")

        if run_btn:
            with st.spinner("Executing…"):
                try:
                    df = pd.read_sql(meta["sql"], engine)
                    st.success(f"✅ {len(df)} rows returned")

                    c1, c2 = st.columns(2)
                    with c1:
                        st.markdown("<div class='section-header'>📄 Result Table</div>",
                                    unsafe_allow_html=True)
                        st.dataframe(df, width='stretch', height=360)
                    with c2:
                        if meta.get("chart"):
                            st.markdown("<div class='section-header'>📈 Chart</div>",
                                        unsafe_allow_html=True)
                            _render_chart(df, meta)

                except Exception as e:
                    st.error(f"❌ Query Error: {e}")

        # Summary table
        st.markdown("<div class='section-header'>📌 All 13 Queries at a Glance</div>",
                    unsafe_allow_html=True)
        summary = [{"#": i+1, "Query": name,
                    "Table(s)": SECTION_LABELS.get(meta["section"], meta["section"])}
                   for i, (name, meta) in enumerate(QUERIES.items())]
        st.dataframe(pd.DataFrame(summary), width='stretch', hide_index=True)

    # ── Custom SQL ──
    with tab2:
        st.markdown("<div class='section-header'>✏️ Write Your Own SQL</div>",
                    unsafe_allow_html=True)
        st.info("""
**MySQL database:** `market`  
**Available tables:** `literacy` | `illiteracy` | `gdp_schooling`
        """)

        custom_sql = st.text_area("SQL Query", height=200, key="custom_sql_area",
            value="""SELECT country, year, adult_literacy_rate, owid_region
FROM   literacy
WHERE  year = 2020
ORDER  BY adult_literacy_rate DESC
LIMIT  10;""")

        col_a, col_b = st.columns([1, 2])
        with col_a:
            run_custom = st.button("▶ Execute", key="run_custom")
        with col_b:
            chart_type = st.selectbox("Chart type", ["none","bar","line","scatter"],
                                       key="custom_chart")

        if run_custom and custom_sql.strip():
            with st.spinner("Running…"):
                try:
                    df = pd.read_sql(custom_sql, engine)
                    st.success(f"✅ {len(df)} rows returned")
                    st.dataframe(df, width='stretch')

                    if chart_type != "none" and len(df) > 0:
                        num_cols = df.select_dtypes("number").columns.tolist()
                        cat_cols = df.select_dtypes("object").columns.tolist()
                        c1, c2, c3 = st.columns(3)
                        with c1:
                            x_col = st.selectbox("X axis", df.columns.tolist(), key="cx")
                        with c2:
                            y_col = st.selectbox("Y axis", num_cols if num_cols else df.columns.tolist(), key="cy")
                        with c3:
                            color_col = st.selectbox("Color", ["none"] + cat_cols, key="cc")

                        color = color_col if color_col != "none" else None
                        LAYOUT = dict(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")

                        if chart_type == "bar":
                            fig = px.bar(df, x=x_col, y=y_col, color=color, template="plotly_dark")
                        elif chart_type == "line":
                            fig = px.line(df, x=x_col, y=y_col, color=color,
                                          template="plotly_dark", markers=True)
                        else:
                            fig = px.scatter(df, x=x_col, y=y_col, color=color,
                                             template="plotly_dark")

                        fig.update_layout(**LAYOUT, font_family="Inter")
                        st.plotly_chart(fig, width='stretch')

                except Exception as e:
                    st.error(f"❌ SQL Error: {e}")
