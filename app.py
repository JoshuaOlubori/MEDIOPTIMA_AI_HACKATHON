
import streamlit as st
import pandas as pd
import plotly.express as px

from global_health_analytics import (
    load_global_health_data,
    prepare_global_health_data,
    render_global_health_analytics,
)


# ============================================================
# MEDIOPTIMA AI
# 10Alytics Global Hackathon 2026
# ============================================================

st.set_page_config(
    page_title="MEDIOPTIMA AI",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ============================================================
# CUSTOM STYLING
# ============================================================

st.markdown(
    """
    <style>
    .main-title {
        font-size: 38px;
        font-weight: 800;
        color: #6741A5;
        margin-bottom: 0;
    }

    .subtitle {
        color: #777777;
        font-size: 15px;
        margin-top: 4px;
    }

    .section-heading {
        font-size: 22px;
        font-weight: 700;
        margin-top: 15px;
    }

    div[data-testid="stMetric"] {
        background-color: rgba(110, 80, 160, 0.07);
        border: 1px solid rgba(110, 80, 160, 0.15);
        padding: 15px;
        border-radius: 10px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# DATA LOADING
# ============================================================

@st.cache_data
def get_project_data():
    raw = load_global_health_data()

    performance, workforce = prepare_global_health_data(raw)

    return raw, performance, workforce


try:
    raw_data, performance, workforce = get_project_data()

except Exception as error:
    st.error(f"Unable to load project datasets: {error}")
    st.info(
        "Confirm that the five CSV datasets are saved "
        "inside the project's data folder."
    )
    st.stop()


# ============================================================
# SIDEBAR NAVIGATION
# ============================================================

st.sidebar.markdown("## MEDIOPTIMA AI")
st.sidebar.caption("Global Healthcare Intelligence")

page = st.sidebar.radio(
    "Navigation",
    [
        "Project Overview",
        "Global Health Analytics",
        "Resource & Capacity Planning",
        "Healthcare Workforce",
        "Data Quality & Methodology",
    ],
)

st.sidebar.divider()

st.sidebar.caption(
    "10Alytics Global Hackathon 2026"
)

st.sidebar.caption(
    "Decision support using historical healthcare indicators."
)


# ============================================================
# SHARED FILTERS
# ============================================================

countries = sorted(
    performance["country_name"].dropna().unique().tolist()
)

years = sorted(
    performance["year"].dropna().astype(int).unique().tolist()
)

st.sidebar.subheader("Analysis filters")

selected_countries = st.sidebar.multiselect(
    "Countries",
    countries,
    default=countries,
    key="main_countries",
)

selected_years = st.sidebar.multiselect(
    "Years",
    years,
    default=years,
    key="main_years",
)

filtered_performance = performance[
    performance["country_name"].isin(selected_countries)
    & performance["year"].isin(selected_years)
].copy()

filtered_workforce = workforce[
    workforce["country_name"].isin(selected_countries)
    & workforce["year"].isin(selected_years)
].copy()


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def mean_value(frame, column):
    if column not in frame.columns:
        return None

    values = pd.to_numeric(frame[column], errors="coerce").dropna()

    if values.empty:
        return None

    return values.mean()


def metric_display(value, suffix="", decimals=2):
    if value is None:
        return "N/A"

    return f"{value:,.{decimals}f}{suffix}"


def require_data(frame):
    if frame.empty:
        st.warning(
            "No records match the selected countries and years. "
            "Please adjust the filters."
        )
        return False

    return True


# ============================================================
# PROJECT OVERVIEW
# ============================================================

if page == "Project Overview":

    st.markdown(
        '<p class="main-title">MEDIOPTIMA AI</p>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<p class="subtitle">'
        'AI-powered global healthcare analytics and '
        'resource optimisation decision support'
        '</p>',
        unsafe_allow_html=True,
    )

    st.divider()

    st.markdown(
        """
        ### Turning healthcare data into better decisions

        MEDIOPTIMA AI analyses healthcare system performance,
        hospital capacity, expenditure and workforce indicators
        to support evidence-based planning by health authorities.
        """
    )

    if require_data(filtered_performance):

        st.subheader("Healthcare intelligence at a glance")

        c1, c2, c3, c4 = st.columns(4)

        c1.metric(
            "Countries analysed",
            f"{filtered_performance['country_name'].nunique():,}",
        )

        c2.metric(
            "Health systems",
            f"{filtered_performance['system_id'].nunique():,}",
        )

        c3.metric(
            "Hospital beds / 1,000",
            metric_display(
                mean_value(filtered_performance, "beds_per_1000")
            ),
        )

        c4.metric(
            "Average ICU occupancy",
            metric_display(
                mean_value(filtered_performance, "icu_occupancy_pct"),
                "%"
            ),
        )

        st.divider()

        left, right = st.columns(2)

        with left:
            st.subheader("Healthcare spending")

            spending = (
                filtered_performance
                .groupby("country_name", as_index=False)
                ["health_spend_per_capita_usd"]
                .mean()
                .dropna()
                .sort_values(
                    "health_spend_per_capita_usd",
                    ascending=False,
                )
            )

            if not spending.empty:
                fig = px.bar(
                    spending,
                    x="country_name",
                    y="health_spend_per_capita_usd",
                    title="Average health spending per capita",
                    labels={
                        "country_name": "Country",
                        "health_spend_per_capita_usd":
                            "USD per person",
                    },
                )

                fig.update_layout(xaxis_tickangle=-45)
                st.plotly_chart(fig, use_container_width=True)

        with right:
            st.subheader("Hospital capacity")

            beds = (
                filtered_performance
                .groupby("country_name", as_index=False)
                ["beds_per_1000"]
                .mean()
                .dropna()
                .sort_values("beds_per_1000", ascending=False)
            )

            if not beds.empty:
                fig = px.bar(
                    beds,
                    x="country_name",
                    y="beds_per_1000",
                    title="Average hospital beds per 1,000 people",
                )

                fig.update_layout(xaxis_tickangle=-45)
                st.plotly_chart(fig, use_container_width=True)

    st.divider()

    st.subheader("What MEDIOPTIMA AI supports")

    col1, col2, col3 = st.columns(3)

    col1.markdown(
        """
        **Resource planning**

        Compare hospital capacity, bed availability
        and healthcare expenditure.
        """
    )

    col2.markdown(
        """
        **Workforce intelligence**

        Examine staffing levels, vacancies
        and workforce pressures.
        """
    )

    col3.markdown(
        """
        **Performance monitoring**

        Identify differences in healthcare
        indicators across countries and time.
        """
    )

    st.info(
        "The supplied dataset contains historical and simulated "
        "indicators. Findings should be interpreted as analytical "
        "decision-support evidence, not verified live conditions."
    )


# ============================================================
# GLOBAL HEALTH ANALYTICS
# ============================================================

elif page == "Global Health Analytics":

    st.markdown("## Global Health Analytics")

    if require_data(filtered_performance):
        render_global_health_analytics()


# ============================================================
# RESOURCE AND CAPACITY PLANNING
# ============================================================

elif page == "Resource & Capacity Planning":

    st.markdown("## Resource & Capacity Planning")

    st.write(
        "Compare healthcare infrastructure, hospital capacity "
        "and expenditure indicators."
    )

    if require_data(filtered_performance):

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Average beds per 1,000",
            metric_display(
                mean_value(filtered_performance, "beds_per_1000")
            ),
        )

        col2.metric(
            "Average ICU occupancy",
            metric_display(
                mean_value(filtered_performance, "icu_occupancy_pct"),
                "%"
            ),
        )

        col3.metric(
            "Average expenditure",
            metric_display(
                mean_value(
                    filtered_performance,
                    "health_spend_per_capita_usd"
                ),
                " USD"
            ),
        )

        st.divider()

        capacity_columns = [
            "country_name",
            "system_name",
            "area_type",
            "population_thousands",
            "hospitals_count",
            "beds_per_1000",
            "icu_occupancy_pct",
            "health_spend_per_capita_usd",
        ]

        available_columns = [
            col for col in capacity_columns
            if col in filtered_performance.columns
        ]

        capacity = filtered_performance[available_columns].copy()

        st.subheader("Healthcare capacity records")

        st.dataframe(
            capacity,
            use_container_width=True,
            hide_index=True,
        )

        st.download_button(
            "Download capacity data",
            capacity.to_csv(index=False).encode("utf-8"),
            file_name="medioptima_capacity_data.csv",
            mime="text/csv",
        )

        st.subheader("Capacity comparison")

        capacity_metric = st.selectbox(
            "Choose an indicator",
            [
                "beds_per_1000",
                "icu_occupancy_pct",
                "hospitals_count",
                "health_spend_per_capita_usd",
            ],
        )

        if capacity_metric in filtered_performance.columns:

            chart_data = (
                filtered_performance
                .groupby("country_name", as_index=False)
                [capacity_metric]
                .mean()
                .dropna()
                .sort_values(capacity_metric, ascending=False)
            )

            if not chart_data.empty:
                fig = px.bar(
                    chart_data,
                    x="country_name",
                    y=capacity_metric,
                    title=f"{capacity_metric.replace('_', ' ').title()} comparison",
                )

                fig.update_layout(xaxis_tickangle=-45)
                st.plotly_chart(fig, use_container_width=True)


# ============================================================
# HEALTHCARE WORKFORCE
# ============================================================

elif page == "Healthcare Workforce":

    st.markdown("## Healthcare Workforce Intelligence")

    if require_data(filtered_workforce):

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Doctors per 1,000",
            metric_display(
                mean_value(filtered_workforce, "doctors_per_1000")
            ),
        )

        col2.metric(
            "Nurses per 1,000",
            metric_display(
                mean_value(filtered_workforce, "nurses_per_1000")
            ),
        )

        col3.metric(
            "Vacancy rate",
            metric_display(
                mean_value(filtered_workforce, "vacancy_rate_pct"),
                "%"
            ),
        )

        st.divider()

        workforce_metrics = [
            "doctors_per_1000",
            "nurses_per_1000",
            "vacancy_rate_pct",
            "burnout_index",
            "international_recruit_pct",
        ]

        available_metrics = [
            col for col in workforce_metrics
            if col in filtered_workforce.columns
            and filtered_workforce[col].notna().any()
        ]

        if available_metrics:

            selected_metric = st.selectbox(
                "Select workforce indicator",
                available_metrics,
            )

            chart_data = (
                filtered_workforce
                .groupby("country_name", as_index=False)
                [selected_metric]
                .mean()
                .dropna()
                .sort_values(selected_metric, ascending=False)
            )

            if not chart_data.empty:

                fig = px.bar(
                    chart_data,
                    x="country_name",
                    y=selected_metric,
                    title=selected_metric.replace("_", " ").title(),
                )

                fig.update_layout(xaxis_tickangle=-45)
                st.plotly_chart(fig, use_container_width=True)

        st.subheader("Workforce records")

        st.dataframe(
            filtered_workforce,
            use_container_width=True,
            hide_index=True,
        )

        st.download_button(
            "Download workforce data",
            filtered_workforce.to_csv(index=False).encode("utf-8"),
            file_name="medioptima_workforce_data.csv",
            mime="text/csv",
        )


# ============================================================
# DATA QUALITY AND METHODOLOGY
# ============================================================

elif page == "Data Quality & Methodology":

    st.markdown("## Data Quality & Methodology")

    st.write(
        "Transparency about the source data, analytical "
        "methods and limitations."
    )

    datasets = {
        "Countries": raw_data["country"],
        "Dates": raw_data["date"],
        "Health performance": raw_data["performance"],
        "Health systems": raw_data["health_system"],
        "Workforce": raw_data["workforce"],
    }

    st.subheader("Dataset inventory")

    inventory = pd.DataFrame(
        [
            {
                "Dataset": name,
                "Records": len(frame),
                "Columns": len(frame.columns),
                "Missing values": int(frame.isna().sum().sum()),
            }
            for name, frame in datasets.items()
        ]
    )

    st.dataframe(
        inventory,
        use_container_width=True,
        hide_index=True,
    )

    st.metric(
        "Total source records",
        f"{sum(len(frame) for frame in datasets.values()):,}",
    )

    st.divider()

    st.subheader("Analytical methods")

    st.markdown(
        """
        **1. Descriptive analysis**

        Mean values and grouped summaries are used to compare
        healthcare indicators across countries and years.

        **2. Trend analysis**

        Historical indicators are grouped by year to examine
        changes over time.

        **3. Resource and capacity analysis**

        Hospital beds, ICU occupancy, hospital counts and
        expenditure are examined as healthcare planning indicators.

        **4. Workforce analysis**

        Doctors, nurses, vacancy rates, burnout index and
        international recruitment are compared across countries.

        **5. Data integration**

        Performance, country, health system, date and workforce
        records are joined using their supplied identifiers.
        """
    )

    st.subheader("Important limitations")

    st.warning(
        """
        - Historical indicators do not represent live hospital conditions.
        - Simulated data must not be presented as verified real-world evidence.
        - Correlation or differences between indicators do not establish causation.
        - Low or high values require contextual interpretation.
        - The platform supports planning; it does not replace expert decisions.
        """
    )

    st.caption(
        "MEDIOPTIMA AI | 10Alytics Global Hackathon 2026"
    )


# ============================================================
# FOOTER
# ============================================================

st.sidebar.divider()

st.sidebar.caption(
    "MEDIOPTIMA AI | Healthcare Intelligence"
)
