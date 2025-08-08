import streamlit as st
import pandas as pd
import mysql.connector
import plotly.express as px

# MySQL connection
def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="123456",  # change if needed
        database="healthcare_db"
    )

def run_query(sql):
    conn = get_connection()
    df = pd.read_sql(sql, conn)
    conn.close()
    return df

st.set_page_config(page_title="COVID-19 Dashboard", layout="wide")
st.title("🌍 COVID-19 Dashboard")

st.sidebar.header("Select Sections to View")

# -------- CASES SECTION --------
show_cases = st.sidebar.checkbox("📊 Cases Section", value=True)
if show_cases:
    show_cases_trends = st.sidebar.checkbox("Show Daily Cases Trends", value=False)
    if show_cases_trends:
        st.subheader("📊 Daily COVID-19 Cases Trends")
        country_cases = st.selectbox(
            "Select Country for Cases",
            run_query("SELECT DISTINCT country_name FROM daily_cases")["country_name"]
        )
        metric_cases = st.selectbox("Select Cases Metric", ["new_cases", "new_deaths"])
        df_cases = run_query(f"""
            SELECT report_date, {metric_cases}
            FROM daily_cases
            WHERE country_name = '{country_cases}'
            ORDER BY report_date
        """)
        if not df_cases.empty:
            fig_cases = px.line(df_cases, x="report_date", y=metric_cases,
                                title=f"{metric_cases.replace('_', ' ').title()} in {country_cases}")
            st.plotly_chart(fig_cases, use_container_width=True)
        else:
            st.warning("No case data found for this country.")

        # Queries for cases
        st.markdown("### 🏆 Top N Countries by Cases")
        n_cases = st.slider("Select N (Cases)", 3, 20, 5, key="cases_topn")
        metric_top_cases = st.selectbox("Metric (Cases)", ["total_cases", "total_deaths", "new_cases", "new_deaths"], key="cases_metric")
        df_top_cases = run_query(f"""
            SELECT country_name, MAX({metric_top_cases}) as total
            FROM daily_cases
            GROUP BY country_name
            ORDER BY total DESC
            LIMIT {n_cases}
        """)
        st.dataframe(df_top_cases)

        st.markdown("### ⚖ Compare Two Countries (Cases)")
        countries_cases = run_query("SELECT DISTINCT country_name FROM daily_cases")["country_name"]
        c1 = st.selectbox("First Country (Cases)", countries_cases, key="cases_c1")
        c2 = st.selectbox("Second Country (Cases)", countries_cases, key="cases_c2")
        compare_metric_cases = st.selectbox("Metric (Compare Cases)", ["total_cases", "total_deaths", "new_cases", "new_deaths"], key="cases_compare_metric")
        df_compare_cases = run_query(f"""
            SELECT country_name, MAX({compare_metric_cases}) as total
            FROM daily_cases
            WHERE country_name IN ('{c1}', '{c2}')
            GROUP BY country_name
        """)
        st.dataframe(df_compare_cases)

# -------- VACCINATIONS SECTION --------
show_vax = st.sidebar.checkbox("💉 Vaccinations Section", value=True)
if show_vax:
    show_vax_trends = st.sidebar.checkbox("Show Daily Vaccination Trends", value=False)
    if show_vax_trends:
        st.subheader("💉 Daily COVID-19 Vaccination Trends")
        country_vax = st.selectbox(
            "Select Country for Vaccinations",
            run_query("SELECT DISTINCT country_name FROM daily_vaccinations")["country_name"]
        )
        metric_vax = st.selectbox("Select Vaccination Metric", ["new_vaccinations"])
        df_vax = run_query(f"""
            SELECT report_date, {metric_vax}
            FROM daily_vaccinations
            WHERE country_name = '{country_vax}'
            ORDER BY report_date
        """)
        if not df_vax.empty:
            fig_vax = px.line(df_vax, x="report_date", y=metric_vax,
                              title=f"{metric_vax.replace('_', ' ').title()} in {country_vax}")
            st.plotly_chart(fig_vax, use_container_width=True)
        else:
            st.warning("No vaccination data found for this country.")

        # Queries for vaccinations
        st.markdown("### 🏆 Top N Countries by Vaccinations")
        n_vax = st.slider("Select N (Vaccinations)", 3, 20, 5, key="vax_topn")
        metric_top_vax = st.selectbox("Metric (Vaccinations)", ["total_vaccinations", "new_vaccinations"], key="vax_metric")
        df_top_vax = run_query(f"""
            SELECT country_name, MAX({metric_top_vax}) as total
            FROM daily_vaccinations
            GROUP BY country_name
            ORDER BY total DESC
            LIMIT {n_vax}
        """)
        st.dataframe(df_top_vax)

        st.markdown("### ⚖ Compare Two Countries (Vaccinations)")
        countries_vax = run_query("SELECT DISTINCT country_name FROM daily_vaccinations")["country_name"]
        v1 = st.selectbox("First Country (Vaccinations)", countries_vax, key="vax_c1")
        v2 = st.selectbox("Second Country (Vaccinations)", countries_vax, key="vax_c2")
        compare_metric_vax = st.selectbox("Metric (Compare Vaccinations)", ["total_vaccinations", "new_vaccinations"], key="vax_compare_metric")
        df_compare_vax = run_query(f"""
            SELECT country_name, MAX({compare_metric_vax}) as total
            FROM daily_vaccinations
            WHERE country_name IN ('{v1}', '{v2}')
            GROUP BY country_name
        """)
        st.dataframe(df_compare_vax)
