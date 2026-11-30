
from pathlib import Path

import pandas as pd
import streamlit as st
import plotly.express as px


# ============================================================
# MEDIOPTIMA AI - GLOBAL HEALTH ANALYTICS
# ============================================================

DATA_DIR = Path(__file__).parent / "data"


@st.cache_data
def load_global_health_data():
    """Load and validate the global health datasets."""

    required_files = {
        "country": "country.csv",
        "date": "date.csv",
        "performance": "fact_health_performance.csv",
        "health_system": "health_system.csv",
        "workforce": "workforce.csv",
    }

    data = {}

    for key, filename in required_files.items():
        path = DATA_DIR / filename

        if not path.exists():
            raise FileNotFoundError(
                f"Required dataset not found: {path}"
            )

        data[key] = pd.read_csv(path)

    return data


def prepare_global_health_data(data):
    """Join datasets using their matching identifiers."""

    countries = data["country"]
    dates = data["date"]
    systems = data["health_system"]
    performance = data["performance"]
    workforce = data["workforce"]

    # Performance dataset
    performance_data = performance.merge(
        systems,
        on=["system_id", "country_id"],
        how="left",
        validate="many_to_one"
    )

    performance_data = performance_data.merge(
        countries,
        on="country_id",
        how="left",
        validate="many_to_one"
    )

    performance_data = performance_data.merge(
        dates,
        on="date_id",
        how="left",
        validate="many_to_one"
    )

    # Workforce dataset
    workforce_data = workforce.merge(
        systems,
        on=["system_id", "country_id"],
        how="left",
        validate="many_to_one"
    )

    workforce_data = workforce_data.merge(
        countries,
        on="country_id",
        how="left",
        validate="many_to_one"
    )

    workforce_data = workforce_data.merge(
        dates,
        on="date_id",
        how="left",
        validate="many_to_one"
    )

    return performance_data, workforce_data


def render_global_health_analytics():
    """Render the Global Health Analytics dashboard."""

    st.title("Global Health Analytics")

    st.caption(
        "Explore healthcare system performance, disease indicators, "
        "healthcare resources and workforce trends across countries."
    )

    try:
        data = load_global_health_data()
        performance, workforce = prepare_global_health_data(data)

    except Exception as error:
        st.error(f"Unable to load analytics data: {error}")
        st.info(
            "Check that all five CSV files are inside the project's data folder."
        )
        return

    if performance.empty:
        st.warning("The health performance dataset contains no records.")
        return

    # --------------------------------------------------------
    # FILTERS
    # --------------------------------------------------------

    st.subheader("Analytics filters")

    country_options = sorted(
        performance["country_name"].dropna().unique().tolist()
    )

    year_options = sorted(
        performance["year"].dropna().astype(int).unique().tolist()
    )

    col1, col2 = st.columns(2)

    with col1:
        selected_countries = st.multiselect(
            "Select countries",
            options=country_options,
            default=country_options
        )

    with col2:
        selected_years = st.multiselect(
            "Select years",
            options=year_options,
            default=year_options
        )

    filtered = performance[
        performance["country_name"].isin(selected_countries)
        & performance["year"].isin(selected_years)
    ].copy()

    filtered_workforce = workforce[
        workforce["country_name"].isin(selected_countries)
        & workforce["year"].isin(selected_years)
    ].copy()

    if filtered.empty:
        st.warning("No records match your selected filters.")
        return

    # --------------------------------------------------------
    # KEY PERFORMANCE INDICATORS
    # --------------------------------------------------------

    st.subheader("Global health indicators")

    metric_columns = st.columns(4)

    indicators = [
        ("Countries", filtered["country_name"].nunique(), ""),
        ("Health systems", filtered["system_id"].nunique(), ""),
        ("Hospital beds / 1,000",
         filtered["beds_per_1000"].mean(), ".2f"),
        ("ICU occupancy",
         filtered["icu_occupancy_pct"].mean(), ".1f"),
    ]

    for column, (label, value, number_format) in zip(
        metric_columns, indicators
    ):
        with column:
            if pd.isna(value):
                st.metric(label, "N/A")
            elif number_format:
                st.metric(label, format(value, number_format))
            else:
                st.metric(label, f"{int(value):,}")

    # --------------------------------------------------------
    # HEALTHCARE PERFORMANCE
    # --------------------------------------------------------

    st.divider()
    st.subheader("Healthcare system performance")

    performance_metrics = [
        "beds_per_1000",
        "icu_occupancy_pct",
        "ed_4hr_pct",
        "elective_wait_weeks",
        "excess_mortality_per_100k",
        "mortality_per_1000",
        "readmission_30d_pct",
        "avg_length_of_stay_days",
        "health_spend_per_capita_usd",
    ]

    available_metrics = [
        metric for metric in performance_metrics
        if metric in filtered.columns
        and filtered[metric].notna().any()
    ]

    if available_metrics:
        selected_metric = st.selectbox(
            "Choose a performance indicator",
            available_metrics
        )

        comparison = (
            filtered.groupby("country_name", as_index=False)[selected_metric]
            .mean()
            .dropna()
            .sort_values(selected_metric, ascending=False)
        )

        if not comparison.empty:
            fig = px.bar(
                comparison,
                x="country_name",
                y=selected_metric,
                title=f"Average {selected_metric} by country",
                labels={
                    "country_name": "Country",
                    selected_metric: selected_metric.replace("_", " ").title()
                }
            )

            fig.update_layout(xaxis_tickangle=-45)
            st.plotly_chart(fig, use_container_width=True)

    # --------------------------------------------------------
    # HEALTHCARE TRENDS
    # --------------------------------------------------------

    st.divider()
    st.subheader("Healthcare trends over time")

    trend_metrics = [
        "beds_per_1000",
        "icu_occupancy_pct",
        "mortality_per_1000",
        "excess_mortality_per_100k",
        "ed_4hr_pct",
        "health_spend_per_capita_usd",
    ]

    available_trends = [
        metric for metric in trend_metrics
        if metric in filtered.columns
        and filtered[metric].notna().any()
    ]

    if available_trends:
        trend_metric = st.selectbox(
            "Select trend indicator",
            available_trends,
            key="global_trend_metric"
        )

        trend_data = (
            filtered.groupby("year", as_index=False)[trend_metric]
            .mean()
            .dropna()
            .sort_values("year")
        )

        if not trend_data.empty:
            fig = px.line(
                trend_data,
                x="year",
                y=trend_metric,
                markers=True,
                title=f"{trend_metric.replace('_', ' ').title()} over time"
            )

            st.plotly_chart(fig, use_container_width=True)

    # --------------------------------------------------------
    # DISEASE INDICATORS
    # --------------------------------------------------------

    st.divider()
    st.subheader("Disease prevalence and health burden")

    disease_metrics = [
        "cardiovascular_prevalence_pct",
        "diabetes_prevalence_pct",
        "respiratory_illness_pct",
        "cancer_incidence_per_100k",
    ]

    available_diseases = [
        metric for metric in disease_metrics
        if metric in filtered.columns
        and filtered[metric].notna().any()
    ]

    if available_diseases:
        disease_metric = st.selectbox(
            "Select disease indicator",
            available_diseases,
            key="global_disease_metric"
        )

        disease_data = (
            filtered.groupby("country_name", as_index=False)[disease_metric]
            .mean()
            .dropna()
            .sort_values(disease_metric, ascending=False)
        )

        if not disease_data.empty:
            fig = px.bar(
                disease_data,
                x="country_name",
                y=disease_metric,
                title=f"{disease_metric.replace('_', ' ').title()} by country"
            )

            fig.update_layout(xaxis_tickangle=-45)
            st.plotly_chart(fig, use_container_width=True)

    # --------------------------------------------------------
    # HEALTHCARE WORKFORCE
    # --------------------------------------------------------

    st.divider()
    st.subheader("Healthcare workforce analytics")

    workforce_metrics = [
        "doctors_per_1000",
        "nurses_per_1000",
        "vacancy_rate_pct",
        "burnout_index",
        "international_recruit_pct",
    ]

    available_workforce = [
        metric for metric in workforce_metrics
        if metric in filtered_workforce.columns
        and filtered_workforce[metric].notna().any()
    ]

    if not filtered_workforce.empty and available_workforce:

        workforce_metric = st.selectbox(
            "Choose workforce indicator",
            available_workforce
        )

        workforce_summary = (
            filtered_workforce.groupby(
                "country_name", as_index=False
            )[workforce_metric]
            .mean()
            .dropna()
            .sort_values(workforce_metric, ascending=False)
        )

        if not workforce_summary.empty:
            fig = px.bar(
                workforce_summary,
                x="country_name",
                y=workforce_metric,
                title=f"{workforce_metric.replace('_', ' ').title()} by country"
            )

            fig.update_layout(xaxis_tickangle=-45)
            st.plotly_chart(fig, use_container_width=True)

    else:
        st.info("No workforce records are available for these filters.")

    # --------------------------------------------------------
    # DATA TABLE
    # --------------------------------------------------------

    st.divider()
    st.subheader("Health performance records")

    display_columns = [
        "country_name",
        "year",
        "year_quarter",
        "system_name",
        "beds_per_1000",
        "icu_occupancy_pct",
        "mortality_per_1000",
        "health_spend_per_capita_usd",
    ]

    display_columns = [
        column for column in display_columns
        if column in filtered.columns
    ]

    st.dataframe(
        filtered[display_columns],
        use_container_width=True,
        hide_index=True
    )

    # --------------------------------------------------------
    # DATA EXPORT
    # --------------------------------------------------------

    csv_data = filtered.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Download filtered health data",
        data=csv_data,
        file_name="medioptima_global_health_analytics.csv",
        mime="text/csv"
    )

    st.caption(
        "MEDIOPTIMA AI | Global Health Analytics. "
        "Aggregated indicators are intended for research, "
        "monitoring and health-system analysis, not individual diagnosis."
    )
