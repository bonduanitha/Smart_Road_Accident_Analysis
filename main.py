import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Smart Road Accident Analysis",
    page_icon="🚦",
    layout="wide",
)

st.markdown(
    """
    <style>
    .block-container { padding-top: 1.5rem; }
    h1 { color: #0f4c81; }
    .stMetric { background-color: #f8fbff; border-radius: 10px; padding: 10px; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🚦 Smart Road Accident Analysis")
st.write("Interactive insights for road safety planning, hotspot identification, and accident prevention.")

# Sample dataset
accident_data = pd.DataFrame(
    [
        {"Month": "Jan", "City": "Hyderabad", "Location": "Miyapur", "Accidents": 48, "Fatalities": 6, "Severity": "Severe"},
        {"Month": "Jan", "City": "Vijayawada", "Location": "Ring Road", "Accidents": 36, "Fatalities": 4, "Severity": "Moderate"},
        {"Month": "Feb", "City": "Hyderabad", "Location": "KPHB", "Accidents": 41, "Fatalities": 5, "Severity": "Severe"},
        {"Month": "Feb", "City": "Warangal", "Location": "Hanamkonda", "Accidents": 28, "Fatalities": 3, "Severity": "Moderate"},
        {"Month": "Mar", "City": "Guntur", "Location": "Nagarjuna Sagar Road", "Accidents": 24, "Fatalities": 2, "Severity": "Moderate"},
        {"Month": "Mar", "City": "Nellore", "Location": "Chennai Bypass", "Accidents": 31, "Fatalities": 4, "Severity": "Severe"},
        {"Month": "Apr", "City": "Hyderabad", "Location": "Secunderabad", "Accidents": 52, "Fatalities": 7, "Severity": "Fatal"},
        {"Month": "Apr", "City": "Vijayawada", "Location": "Auto Nagar", "Accidents": 35, "Fatalities": 4, "Severity": "Severe"},
        {"Month": "May", "City": "Warangal", "Location": "Kazipet", "Accidents": 29, "Fatalities": 3, "Severity": "Moderate"},
        {"Month": "May", "City": "Guntur", "Location": "Gorantla", "Accidents": 26, "Fatalities": 2, "Severity": "Moderate"},
        {"Month": "Jun", "City": "Hyderabad", "Location": "HITEC City", "Accidents": 58, "Fatalities": 8, "Severity": "Fatal"},
        {"Month": "Jun", "City": "Nellore", "Location": "Trunk Road", "Accidents": 34, "Fatalities": 4, "Severity": "Severe"},
    ]
)

st.sidebar.header("📊 Filters")
selected_cities = st.sidebar.multiselect(
    "Select cities",
    options=sorted(accident_data["City"].unique()),
    default=sorted(accident_data["City"].unique()),
)
selected_severity = st.sidebar.multiselect(
    "Select severity",
    options=sorted(accident_data["Severity"].unique()),
    default=sorted(accident_data["Severity"].unique()),
)

filtered_data = accident_data[
    accident_data["City"].isin(selected_cities)
    & accident_data["Severity"].isin(selected_severity)
]

if filtered_data.empty:
    st.warning("No matching accident records found for the selected filters.")
    st.stop()

# KPIs
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Total Accidents", f"{filtered_data['Accidents'].sum():,}")
with col2:
    st.metric("Fatalities", f"{filtered_data['Fatalities'].sum():,}")
with col3:
    st.metric("High Risk Locations", filtered_data.groupby("Location")["Accidents"].sum().idxmax())
with col4:
    st.metric("Most Active City", filtered_data.groupby("City")["Accidents"].sum().idxmax())

st.success("The dashboard is now complete with interactive filters, visual insights, and a modern layout.")

# Tabs
overview_tab, details_tab, recommendations_tab = st.tabs(["Overview", "Accident Data", "Recommendations"])

with overview_tab:
    st.subheader("📈 Accident Trend")
    trend = (
        filtered_data.groupby("Month", as_index=False)
        .agg(Accidents=("Accidents", "sum"), Fatalities=("Fatalities", "sum"))
    )
    fig_line = px.line(trend, x="Month", y="Accidents", markers=True, title="Monthly Accident Trend")
    fig_line.update_traces(line_color="#0f4c81", marker_color="#ff7f50")
    st.plotly_chart(fig_line, use_container_width=True)

    col_a, col_b = st.columns(2)
    with col_a:
        city_summary = (
            filtered_data.groupby("City", as_index=False)
            .agg(Accidents=("Accidents", "sum"), Fatalities=("Fatalities", "sum"))
            .sort_values("Accidents", ascending=False)
        )
        fig_bar = px.bar(city_summary, x="City", y="Accidents", color="Fatalities", title="Accidents by City")
        st.plotly_chart(fig_bar, use_container_width=True)
    with col_b:
        severity_summary = (
            filtered_data.groupby("Severity", as_index=False)
            .agg(Accidents=("Accidents", "sum"), Fatalities=("Fatalities", "sum"))
        )
        fig_pie = px.pie(severity_summary, names="Severity", values="Accidents", title="Severity Distribution")
        st.plotly_chart(fig_pie, use_container_width=True)

with details_tab:
    st.subheader("📋 Detailed Accident Records")
    st.dataframe(filtered_data.sort_values("Accidents", ascending=False), use_container_width=True)

    csv = filtered_data.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="Download filtered data",
        data=csv,
        file_name="road_accidents.csv",
        mime="text/csv",
    )

with recommendations_tab:
    st.subheader("💡 Safety Recommendations")
    st.info("Priority actions based on current hotspot patterns and severity trends.")

    st.markdown(
        """
        - Increase traffic monitoring near high-accident corridors.
        - Improve street lighting and road signage in urban hotspots.
        - Enforce speed limits and drunk-driving checks during peak accident months.
        - Deploy emergency response planning for fatality-prone locations.
        """
    )

    risky_locations = (
        filtered_data.groupby("Location", as_index=False)
        .agg(Accidents=("Accidents", "sum"), Fatalities=("Fatalities", "sum"))
        .sort_values(["Accidents", "Fatalities"], ascending=False)
        .head(5)
    )
    st.dataframe(risky_locations, use_container_width=True)