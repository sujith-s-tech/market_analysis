# 📚 Global Literacy Analysis
### A Data Analytics Mini Project | Guvi – Data Science Program

---

## 📌 Project Overview

**Global Literacy Analysis** is an end-to-end data analytics project that examines
literacy trends, illiteracy patterns, schooling years, and their relationship with
economic indicators (GDP per capita) across countries worldwide.

The project covers the **full data pipeline**:

```
Data Collection → Data Cleaning → MySQL Storage → SQL Analysis → Streamlit Dashboard
```

The goal is to uncover meaningful insights such as:
- Which countries lead or lag in adult and youth literacy?
- How does GDP per capita relate to average years of schooling?
- What is the gender gap in youth literacy across regions?
- How has illiteracy changed over decades?

---

## 🗃️ Data Sources

All datasets were sourced from **Our World in Data (OWID)**:

| Dataset | Description |
|---|---|
| Adult Literacy Rate | % of adults (15+) who are literate |
| Youth Literacy Rate | % of youth (15–24) by gender |
| Literate & Illiterate Population | Historical illiteracy rates |
| GDP per Capita | World Bank PPP-adjusted GDP |
| Literacy vs Schooling | Avg years of education + literacy |

---

## 🧱 Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.12 |
| Data Processing | Pandas, NumPy |
| Database | MySQL (via PyMySQL + SQLAlchemy) |
| Visualization | Plotly Express, Plotly Graph Objects |
| Dashboard | Streamlit (multi-page app) |
| Notebook | Jupyter Notebook (EDA + data push) |

---

## 🗄️ Database Schema

**Database Name:** `market`
**Connection:** `localhost:3306` | User: `root`

---

### 📘 Table 1: `literacy`
Stores adult and youth literacy rates with derived features.

| Column | Type | Description |
|---|---|---|
| `country` | VARCHAR | Country name |
| `code` | VARCHAR | ISO country code |
| `year` | INT | Year of observation |
| `adult_literacy_rate` | FLOAT | % adults (15+) who can read & write |
| `youth_literacy_rate_male` | FLOAT | % male youth (15–24) literate |
| `youth_literacy_rate_female` | FLOAT | % female youth (15–24) literate |
| `owid_region` | VARCHAR | Continent/region (Africa, Asia, Europe…) |
| `gender_gap` | FLOAT | Male − Female youth literacy rate |
| `youth_avg_literacy_rate` | FLOAT | Average of male + female youth rates |
| `adult_illiteracy_rate` | FLOAT | 100 − adult_literacy_rate |
| `literacy_level` | VARCHAR | Low / Medium / High / Very High |
| `decade` | INT | Decade bucket (e.g., 2020, 2010…) |

---

### 📕 Table 2: `illiteracy`
Stores historical illiteracy rate and derived classification columns.

| Column | Type | Description |
|---|---|---|
| `country` | VARCHAR | Country name |
| `code` | VARCHAR | ISO country code |
| `year` | INT | Year of observation |
| `illiteracy_rate` | FLOAT | % of population who cannot read/write |
| `literacy_rate` | FLOAT | % of population who can read/write |
| `literacy_level` | VARCHAR | Categorized literacy level |
| `illiteracy_level` | VARCHAR | Very Low / Low / High / Very High |
| `literacy_illiteracy_ratio` | FLOAT | literacy_rate ÷ illiteracy_rate ratio |

---

### 📗 Table 3: `gdp_schooling`
Combines GDP per capita with average years of schooling and population data.

| Column | Type | Description |
|---|---|---|
| `country` | VARCHAR | Country name |
| `code` | VARCHAR | ISO country code |
| `year` | INT | Year of observation |
| `gdp_per_capita` | FLOAT | GDP per capita (PPP, constant 2017 $) |
| `owid_region` | VARCHAR | Continent/region |
| `literacy_rate` | FLOAT | Adult literacy rate |
| `avg_years_schooling` | FLOAT | Average years of education (15–64 age) |
| `population_historical` | FLOAT | Total population |
| `decade` | INT | Decade bucket |
| `education_index` | FLOAT | literacy_rate × avg_years_schooling / 100 |
| `gdp_per_capita_per_year_schooling` | FLOAT | GDP per capita ÷ avg_years_schooling |

---

## 🔄 Data Pipeline

```
Step 1 – Load Raw CSVs from OWID API
         ↓
Step 2 – Merge DataFrames
         (df_adult + df_youth  →  df_literacy)
         (df_ilt               →  df_illiteracy)
         (df_gdp + df_ays      →  df_gdp_schooling)
         ↓
Step 3 – Clean & Transform
         • Rename long column names
         • Fix data types (category, int, float)
         • Remove duplicates
         • Handle missing values (median / mode fill)
         • Filter: year >= 1990
         ↓
Step 4 – Feature Engineering
         • gender_gap              = male − female youth literacy
         • adult_illiteracy_rate   = 100 − adult_literacy_rate
         • literacy_level          = pd.cut() → Low/Medium/High/Very High
         • decade                  = year // 10 * 10
         • education_index         = literacy_rate × avg_years_schooling
         • gdp_per_capita_per_year_schooling
         ↓
Step 5 – Push to MySQL (market database)
         df_literacy.to_sql("literacy",     engine, if_exists='replace')
         df_illiteracy.to_sql("illiteracy", engine, if_exists='replace')
         df_gdp_schooling.to_sql("gdp_schooling", engine, if_exists='replace')
```

---

## 🧮 SQL Queries (13 Queries)

### literacy Table Queries

**Q1 – Top 5 countries with highest adult literacy in 2020**
```sql
SELECT country, ROUND(adult_literacy_rate, 2) AS adult_literacy_rate
FROM   literacy
WHERE  year = 2020
ORDER  BY adult_literacy_rate DESC
LIMIT  5;
```

**Q2 – Countries where female youth literacy < 80%**
```sql
SELECT country, year,
       ROUND(youth_literacy_rate_female, 2) AS youth_literacy_rate_female,
       owid_region
FROM   literacy
WHERE  youth_literacy_rate_female < 80
ORDER  BY youth_literacy_rate_female;
```

**Q3 – Average adult literacy per continent (2020)**
```sql
SELECT owid_region AS continent,
       ROUND(AVG(adult_literacy_rate), 2) AS avg_adult_literacy
FROM   literacy
WHERE  year = 2020
GROUP  BY owid_region
ORDER  BY avg_adult_literacy DESC;
```

---

### illiteracy Table Queries

**Q4 – Countries with illiteracy % > 20% in 2000**
```sql
SELECT country, ROUND(illiteracy_rate, 2) AS illiteracy_rate
FROM   illiteracy
WHERE  year = 2000 AND illiteracy_rate > 20
ORDER  BY illiteracy_rate DESC;
```

**Q5 – Trend of illiteracy % for India (2000–2020)**
```sql
SELECT year, ROUND(illiteracy_rate, 2) AS illiteracy_rate
FROM   illiteracy
WHERE  country = 'India' AND year BETWEEN 2000 AND 2020
ORDER  BY year;
```

**Q6 – Top 10 countries with largest illiterate population (latest year)**
```sql
SELECT country, year,
       ROUND(illiteracy_rate * population_historical / 100, 0) AS illiterate_population
FROM   gdp_schooling g
JOIN   illiteracy    i USING (country, year)
WHERE  (country, year) IN (
    SELECT country, MAX(year) FROM illiteracy GROUP BY country
)
ORDER  BY illiterate_population DESC
LIMIT  10;
```

---

### gdp_schooling Table Queries

**Q7 – Countries with avg_years_schooling > 7 and gdp_per_capita < 5000**
```sql
SELECT country, year,
       ROUND(avg_years_schooling, 2) AS avg_years_schooling,
       ROUND(gdp_per_capita, 0)      AS gdp_per_capita,
       owid_region
FROM   gdp_schooling
WHERE  avg_years_schooling > 7 AND gdp_per_capita < 5000
ORDER  BY gdp_per_capita DESC;
```

**Q8 – Rank countries by GDP per schooling year (2020)**
```sql
SELECT country,
       ROUND(gdp_per_capita, 0)                           AS gdp_per_capita,
       ROUND(avg_years_schooling, 2)                       AS avg_years_schooling,
       ROUND(gdp_per_capita_per_year_schooling, 0)         AS gdp_per_schooling_year,
       RANK() OVER (ORDER BY gdp_per_capita_per_year_schooling DESC) AS rnk
FROM   gdp_schooling
WHERE  year = 2020
ORDER  BY rnk LIMIT 20;
```

**Q9 – Global average schooling years per year**
```sql
SELECT year, ROUND(AVG(avg_years_schooling), 3) AS global_avg_schooling
FROM   gdp_schooling
WHERE  year >= 1950
GROUP  BY year ORDER BY year;
```

---

### Join Queries

**Q10 – Top 10 countries with highest GDP but lowest schooling (< 6 years) in 2020**
```sql
SELECT country,
       ROUND(gdp_per_capita, 0)      AS gdp_per_capita,
       ROUND(avg_years_schooling, 2) AS avg_years_schooling,
       owid_region
FROM   gdp_schooling
WHERE  year = 2020 AND avg_years_schooling < 6
ORDER  BY gdp_per_capita DESC LIMIT 10;
```

**Q11 – High illiterate population despite > 10 avg schooling years**
```sql
SELECT i.country, i.year,
       ROUND(i.illiteracy_rate * g.population_historical / 100, 0) AS illiterate_population,
       ROUND(g.avg_years_schooling, 2) AS avg_years_schooling
FROM   illiteracy    i
JOIN   gdp_schooling g ON i.country = g.country AND i.year = g.year
WHERE  g.avg_years_schooling > 10
  AND  (i.illiteracy_rate * g.population_historical / 100) > 1000000
ORDER  BY illiterate_population DESC LIMIT 20;
```

**Q12 – Literacy rates and GDP per capita for India (last 20 years)**
```sql
SELECT l.year,
       ROUND(l.adult_literacy_rate, 2) AS adult_literacy_rate,
       ROUND(g.gdp_per_capita, 0)       AS gdp_per_capita
FROM   literacy      l
JOIN   gdp_schooling g ON l.country = g.country AND l.year = g.year
WHERE  l.country = 'India'
ORDER  BY l.year LIMIT 20;
```

**Q13 – Youth literacy gender gap for countries with GDP > $30,000 (2020)**
```sql
SELECT l.country,
       ROUND(l.youth_literacy_rate_male,   2) AS youth_lit_male,
       ROUND(l.youth_literacy_rate_female, 2) AS youth_lit_female,
       ROUND(l.gender_gap, 2)                 AS gender_gap,
       ROUND(g.gdp_per_capita, 0)             AS gdp_per_capita
FROM   literacy      l
JOIN   gdp_schooling g ON l.country = g.country AND l.year = g.year
WHERE  l.year = 2020 AND g.gdp_per_capita > 30000
ORDER  BY gender_gap DESC;
```

---

## 💻 Streamlit App – Multi-Page Dashboard

### 🏠 Page 1 – Home
- Hero banner with project title and description
- **4 KPI metric cards**: Countries tracked, Latest year, Avg literacy (2020), Avg GDP (2020)
- Navigation guide to all pages
- Full database schema reference

### 🧮 Page 2 – SQL Query Executor
- Dropdown to select any of the **13 pre-built queries**
- SQL shown with syntax highlighting
- **Run → Result Table + Auto Chart** (bar / line / scatter based on query type)
- **Custom SQL editor** — write any query against the MySQL database
- Manual chart type and axis selectors

### 📊 Page 3 – EDA Visualizations

| Tab | Charts Included |
|---|---|
| 🌍 Literacy Overview | Histogram, Regional bar, World Choropleth Map, Top 15 / Bottom 15 |
| 📉 Illiteracy Trends | Global area trend, Multi-country comparison line, Illiteracy ratio scatter |
| 💰 GDP & Schooling | Scatter (schooling vs GDP + trendline), Box by region, Education index over time |
| ⚖️ Gender Gap | Grouped bar (male vs female by region), Top 20 gap bar, Male vs Female scatter |

### 🌏 Page 4 – Country Profile
- Country + Year selectors
- **5 KPI cards**: Adult Literacy, Illiteracy %, GDP/Capita, Avg Schooling Years, Region
- 3 time-series charts (literacy rates, GDP & schooling dual-axis, illiteracy area)
- Regional comparison bar (selected country highlighted in red)
- Raw data expander for all 3 MySQL tables

---

## 📁 Project Structure

```
mini_project_2 (Global Literacy analysis)/
│
├── EDA_notebook.ipynb          ← Data loading, cleaning, EDA, MySQL push
├── app.py                      ← Main Streamlit app (MySQL connection + routing)
├── requirements.txt            ← Python dependencies
├── README.md                   ← This file
│
└── pages_src/                  ← Streamlit page modules
    ├── __init__.py
    ├── home.py                 ← Home / landing page
    ├── sql_executor.py         ← SQL Query Executor
    ├── eda_viz.py              ← EDA Visualizations (4 tabs)
    └── country_profile.py      ← Country Profile page
```

---

## ⚙️ How to Run

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Ensure MySQL is Running
Make sure the `market` database exists with the 3 tables pushed from the notebook.

### 3. Launch the App
```bash
streamlit run app.py
```

### 4. Open Browser
```
http://localhost:8501
```

---

## 📊 Key Insights from EDA Graphs

---

### 🌍 Tab 1 – Literacy Overview

#### 📊 Histogram – Distribution of Adult Literacy (2020)
- The distribution is **heavily left-skewed**, with a dominant spike near **95–100%**, indicating that the majority of countries have achieved near-complete adult literacy.
- A secondary cluster exists around **40–60%**, representing persistently low-literacy nations, mostly in Sub-Saharan Africa.
- Very few countries fall in the 60–80% "middle" zone — suggesting a **polarized global literacy landscape** rather than a gradual spectrum.

#### 📊 Horizontal Bar – Avg Adult Literacy by Region (2020)
- **Europe & Central Asia** and **North America** top the chart with averages close to **98–99%**.
- **Sub-Saharan Africa** records the lowest regional average (~65%), lagging behind all other regions by a wide margin.
- **South Asia** and **Latin America & Caribbean** sit in the middle range (~75–85%), reflecting mixed progress across countries within those regions.

#### 🗺️ Choropleth Map – World Literacy Map (2020)
- Darker blue shades concentrate in **Europe, North America, East Asia, and Central Asia**, indicating high literacy.
- Large portions of **West and Central Africa** appear near-white (low literacy), visually highlighting the global disparity.
- Countries like **Niger, Mali, Chad, and South Sudan** fall below 40% — among the lowest in the world.
- **India and Southeast Asia** show medium-to-high literacy with noticeable variation by country.

#### 📊 Top 15 & Bottom 15 Bar Charts
- **Top 15 (Highest Literacy):** Countries like **Uzbekistan, Tajikistan, Azerbaijan, Russia** achieve near 100%. The top performers are concentrated in Central Asia, Eastern Europe, and parts of East Asia.
- **Bottom 15 (Lowest Literacy):** **Niger (~19%), Mali (~31%), Chad (~26%), South Sudan (~35%)** occupy the bottom. Almost all are Sub-Saharan African nations, reflecting the region's systemic educational challenges.

---

### 📉 Tab 2 – Illiteracy Trends

#### 📈 Area Chart – Global Average Illiteracy Rate (All Years)
- Global illiteracy has dropped **from around 40% in the 1950s to under 15% by the 2020s** — a dramatic 60-year improvement.
- The steepest decline occurred between **1970–2000**, driven by mass education campaigns, especially in Asia and Latin America.
- The rate of decline has **slowed after 2010**, suggesting that the remaining illiterate population is harder to reach (conflict zones, poverty, gender barriers).

#### 📈 Multi-Country Line Chart – Illiteracy Trend Comparison
- **China** showed one of the sharpest drops — from ~40% illiteracy in the 1980s to under 5% by 2020, driven by large-scale education investment.
- **India** shows steady improvement (from ~50% to ~26% illiteracy), but progress is slower due to population size and rural challenges.
- **Nigeria and Egypt** show slower improvement trajectories, still hovering above 20–30% illiteracy.
- **Brazil** has improved significantly, with illiteracy dropping from ~25% to ~7%, reflecting consistent social investment.

#### 🔵 Scatter – Illiteracy Rate vs Literacy:Illiteracy Ratio
- Countries with **very low illiteracy rates** (near 0%) show extremely high literacy:illiteracy ratios (500:1 or more), creating a sharp hyperbolic curve.
- Countries categorized as **"Very High Illiteracy"** cluster in the bottom-left, showing both high illiteracy and low ratios.
- The plot clearly separates countries into two distinct groups: those that have largely solved illiteracy vs. those still struggling — with very few in-between.

---

### 💰 Tab 3 – GDP & Schooling

#### 🔵 Scatter – Schooling Years vs GDP per Capita (2020)
- There is a **strong positive correlation** between average years of schooling and GDP per capita — countries with more education are wealthier.
- The dashed white **trendline** confirms this linear relationship clearly.
- **Key outlier — Gulf States (e.g., Qatar, UAE, Kuwait):** These countries show **very high GDP per capita ($40,000–$80,000)** but relatively **lower schooling years (~7–9 years)**, indicating wealth driven by oil rather than education.
- **Sub-Saharan African countries** cluster in the bottom-left — low schooling (<5 years) and low GDP (<$3,000).
- **Europe and North America** cluster in the top-right — 12–14 years of schooling, GDP >$30,000.

#### 📦 Box Plot – Schooling Year Distribution by Region
- **North America and Europe** show tight distributions with medians around **12–14 years**, indicating consistent high educational attainment.
- **Sub-Saharan Africa** has the widest spread and lowest median (~4–5 years), reflecting high inequality within the region.
- **South Asia** shows a median around 5–6 years with significant outliers, showing progress but with deep disparities.
- **East Asia & Pacific** shows a rising trend, with many countries now matching or exceeding global averages.

#### 📈 Line Chart – Education Index by Region Over Time
- All regions show an **upward trend** in Education Index (literacy × schooling) since 1990, reflecting global progress.
- **Europe & Central Asia** consistently leads with the highest education index across all years.
- **Sub-Saharan Africa** starts lowest but shows the **steepest improvement rate** in recent decades, catching up from a very low base.
- The lines for all regions are converging slightly, suggesting a **gradual closing of the global education gap**, though disparities remain large.

---

### ⚖️ Tab 4 – Gender Gap

#### 📊 Grouped Bar – Youth Literacy: Male vs Female by Region (2020)
- In **Europe, North America, and East Asia**, male and female youth literacy rates are nearly identical (both ~99%), indicating gender parity.
- In **South Asia** and **Sub-Saharan Africa**, a visible gap exists — male literacy is consistently higher than female.
- **Sub-Saharan Africa** shows the largest regional gender gap: male youth literacy ~78%, female ~68%, a **~10 percentage point difference**.
- Interestingly, in **Latin America & Caribbean**, female youth literacy slightly **exceeds** male literacy, a trend seen in several developing economies.

#### 📊 Horizontal Bar – Top 20 Largest Gender Gaps (2020)
- **Niger, Mali, and Chad** top the list with gender gaps exceeding **20–30 percentage points** (male far above female).
- Most of the top 20 high-gap countries are in **West Africa and South Asia** (e.g., Pakistan, Yemen).
- Even some **middle-income countries** appear in this list, showing that gender gaps are not purely about economic poverty.
- The chart uses a **RdBu_r color scale**, making high-gap countries visually striking in red — emphasizing the urgency.

#### 🔵 Scatter – Male vs Female Youth Literacy (2020)
- The **diagonal dashed line** represents perfect gender parity (male = female literacy).
- Most high-literacy countries cluster tightly **on or above the diagonal**, indicating parity or female advantage.
- Low-literacy countries (bottom-left) fall **below the diagonal** — females systematically underperform males.
- The scatter clearly shows a **two-cluster pattern**: a tight high-parity cluster (Europe/Asia) and a dispersed low-parity cluster (Africa).
- Countries farthest below the diagonal line represent the most urgent targets for gender-focused literacy interventions.

---

### 🔑 Summary of Key Takeaways

| Theme | Insight |
|---|---|
| 🌍 Global literacy | 85%+ of the world is now literate (2020), up from 60% in 1970 |
| 📉 Illiteracy decline | Global illiteracy dropped from ~40% (1950s) → <15% (2020s) |
| 🏆 Top performers | Central Asia & Europe consistently near 99–100% literacy |
| ⚠️ Lagging regions | Sub-Saharan Africa average ~65%; Niger, Mali, Chad below 40% |
| 💰 GDP correlation | Strong positive link between schooling years and GDP — except oil-rich Gulf states |
| ⚖️ Gender gap | Worst in West Africa & South Asia; Latin America shows female literacy leads |
| 📈 Fastest improver | China reduced illiteracy from ~40% to <5% in under 40 years |
| 🇮🇳 India | Steady improvement — literacy 74% → ~80% and GDP rising, but large absolute illiterate population remains |

---

## 👤 Author

**Project:** Mini Project 2 – Global Literacy Analysis
**Program:** Data Science & AI | Guvi
**Tools:** Python · Pandas · MySQL · Plotly · Streamlit · Jupyter Notebook
