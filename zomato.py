import streamlit as st
import pandas as pd
import plotly.express as px
from scipy.stats import kruskal, ttest_ind

# Helper: Kruskal–Wallis summary

def kruskal_summary(df, target, group_cols):
    rows = []
    for col in group_cols:
        groups = []
        for name, g in df.groupby(col)[target]:
            g_clean = g.dropna()
            if len(g_clean) > 0:
                groups.append(g_clean.values)
        if len(groups) > 1:
            stat, p = kruskal(*groups)
            rows.append(
                {
                    "Variable": col,
                    "p_value": float(f"{p:.3f}"),
                }
            )
    return pd.DataFrame(rows)



# Load & prepare data

@st.cache_data
def load_data():
    # Load data
    df = pd.read_excel("Zomato Dataset Clean.xlsx")

    # Merubah data type
    df["Order_Date"] = pd.to_datetime(df["Order_Date"], errors="coerce")
    df["Time_Orderd"] = pd.to_datetime(df["Time_Orderd"], errors="coerce")
    df["Time_Order_picked"] = pd.to_datetime(df["Time_Order_picked"], errors="coerce")

    # Buat kolom jam pemesanan
    df["order_hour"] = df["Time_Orderd"].dt.hour

    return df


df = load_data()

st.set_page_config(
    page_title="Zomato Delivery Performance Dashboard",
    layout="wide"
)


# Sidebar filters & nav

st.sidebar.title("Filters & Navigation")

page = st.sidebar.radio(
    "Page",
    ["Overview", "Delivery Time", "Service Quality", "Recommendations"]
)

city_filter = st.sidebar.multiselect(
    "Filter by City",
    options=sorted(df["City"].dropna().unique()),
    default=sorted(df["City"].dropna().unique())
)

traffic_filter = st.sidebar.multiselect(
    "Filter by Traffic",
    options=sorted(df["Road_traffic_density"].dropna().unique()),
    default=sorted(df["Road_traffic_density"].dropna().unique())
)

weather_filter = st.sidebar.multiselect(
    "Filter by Weather",
    options=sorted(df["Weather_conditions"].dropna().unique()),
    default=sorted(df["Weather_conditions"].dropna().unique())
)

festival_filter = st.sidebar.multiselect(
    "Filter by Festival",
    options=sorted(df["Festival"].dropna().unique()),
    default=sorted(df["Festival"].dropna().unique())
)

# Terapkan filter
df_filtered = df[
    df["City"].isin(city_filter)
    & df["Road_traffic_density"].isin(traffic_filter)
    & df["Weather_conditions"].isin(weather_filter)
    & df["Festival"].isin(festival_filter)
]


# Page 1: Overview

if page == "Overview":
    st.title("Zomato Delivery Performance Dashboard – Overview")

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Deliveries", f"{len(df_filtered):,}")
    col2.metric("Delivery Persons", df_filtered["Delivery_person_ID"].nunique())
    col3.metric("Median Delivery Time (min)", f"{df_filtered['Time_taken (min)'].median():.1f}")
    col4.metric("Median Rating", f"{df_filtered['Delivery_person_Ratings'].median():.2f}")

    st.markdown("### Orders by City")
    city_counts = df_filtered["City"].value_counts().reset_index()
    city_counts.columns = ["City", "Orders"]
    fig_city = px.bar(
        city_counts,
        x="City",
        y="Orders",
        text="Orders",
        title="Number of Orders by City",
    )
    fig_city.update_traces(textposition="outside")
    st.plotly_chart(fig_city, width="stretch")

    st.markdown("### Orders by Traffic Density")
    traffic_counts = df_filtered["Road_traffic_density"].value_counts().reset_index()
    traffic_counts.columns = ["Road_traffic_density", "Orders"]
    fig_traf = px.bar(
        traffic_counts,
        x="Road_traffic_density",
        y="Orders",
        text="Orders",
        title="Number of Orders by Road Traffic Density",
    )
    fig_traf.update_traces(textposition="outside")
    st.plotly_chart(fig_traf, width="stretch")


# Page 2: Delivery Time

elif page == "Delivery Time":
    st.title("Delivery Time Analysis")

    # --- KPI khusus halaman Delivery Time ---
    k1, k2 = st.columns(2)
    k1.metric("Total Deliveries (filtered)", f"{len(df_filtered):,}")
    k2.metric("Median Delivery Time (min)", f"{df_filtered['Time_taken (min)'].median():.1f}")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("### Distribution of Delivery Time (min)")
        fig_hist = px.histogram(
            df_filtered,
            x="Time_taken (min)",
            nbins=30,
            title="Histogram of Delivery Time (min)",
        )
        st.plotly_chart(fig_hist, width="stretch")

    with col2:
        st.markdown("### Delivery Time by City")
        fig_box_city = px.box(
            df_filtered,
            x="City",
            y="Time_taken (min)",
            title="Delivery Time by City",
        )
        st.plotly_chart(fig_box_city, width="stretch")

    st.markdown("### Delivery Time by Traffic and Weather")
    col3, col4 = st.columns(2)
    with col3:
        fig_box_traf = px.box(
            df_filtered,
            x="Road_traffic_density",
            y="Time_taken (min)",
            title="Delivery Time by Road Traffic Density",
        )
        st.plotly_chart(fig_box_traf, width="stretch")
    with col4:
        fig_box_weather = px.box(
            df_filtered,
            x="Weather_conditions",
            y="Time_taken (min)",
            title="Delivery Time by Weather Conditions",
        )
        st.plotly_chart(fig_box_weather, width="stretch")

    st.markdown("### Delivery Time by Vehicle Condition and Type")
    col5, col6 = st.columns(2)
    with col5:
        fig_box_veh_cond = px.box(
            df_filtered,
            x="Vehicle_condition",
            y="Time_taken (min)",
            title="Delivery Time by Vehicle Condition",
        )
        st.plotly_chart(fig_box_veh_cond, width="stretch")
    with col6:
        fig_box_veh_type = px.box(
            df_filtered,
            x="Type_of_vehicle",
            y="Time_taken (min)",
            title="Delivery Time by Type of Vehicle",
        )
        st.plotly_chart(fig_box_veh_type, width="stretch")

    st.markdown("### Time-of-Day Pattern")
    time_group = (
        df_filtered
        .groupby("order_hour")["Time_taken (min)"]
        .agg(["mean", "count"])
        .reset_index()
        .sort_values("order_hour")
    )
    fig_time = px.line(
        time_group,
        x="order_hour",
        y="mean",
        title="Average Delivery Time by Hour of Day",
        labels={"order_hour": "Hour of Day", "mean": "Avg Time (min)"},
    )
    st.plotly_chart(fig_time, width="stretch")

    st.info(
        "Around midday, the number of orders and active riders is low, "
        "but average delivery time is relatively high. From late afternoon "
        "into the evening, both orders and riders increase and delivery time "
        "becomes more stable, suggesting a capacity mismatch around midday."
    )

    # --- Kruskal–Wallis + t-test section for Delivery Time ---
    with st.expander("Statistical Test – Kruskal–Wallis & T-test (Delivery Time)"):
        group_cols_time = [
            "City",
            "Road_traffic_density",
            "Weather_conditions",
            "Vehicle_condition",
            "Type_of_vehicle",
        ]
        kw_time = kruskal_summary(df_filtered, "Time_taken (min)", group_cols_time)

        # buat versi yang sudah dibulatkan 3 desimal
        kw_time_round = kw_time.copy()

        st.markdown("**Kruskal–Wallis test for Time_taken (min)**")
        st.dataframe(kw_time_round)
        st.markdown(
            "Most p-values are **0.000**, which means "
            "**p < 0.05** for these variables. Delivery time is significantly "
            "different across cities, traffic levels, weather conditions, "
            "vehicle conditions, and vehicle types."
        )

        # Independent t-test: Festival vs Non-festival for delivery time
        st.markdown("---")
        st.markdown("**Independent t-test: Festival vs Non-Festival (Delivery Time)**")

        fest = df_filtered[df_filtered["Festival"] == "Yes"]["Time_taken (min)"].dropna()
        non_fest = df_filtered[df_filtered["Festival"] == "No"]["Time_taken (min)"].dropna()

        if len(fest) > 1 and len(non_fest) > 1:
            t_stat, p_val = ttest_ind(fest, non_fest, equal_var=False)
            st.write(
                f"Median Time (Festival) = {fest.median():.2f} min, "
                f"Median Time (Non-Festival) = {non_fest.median():.2f} min"
            )
            st.write(f"p-value = {p_val:.3f}")
            st.markdown(
                "Because the p-value is **0.000** when rounded (that is, "
                "**p < 0.05**), delivery time on festival days is "
                "significantly different from non-festival days."
            )
        else:
            st.warning("Not enough data to run t-test for Festival vs Non-Festival.")


# Page 3: Service Quality

elif page == "Service Quality":
    st.title("Service Quality – Delivery Person Ratings")

    # --- KPI khusus halaman Service Quality ---
    k1, k2 = st.columns(2)
    k1.metric("Total Deliveries (filtered)", f"{len(df_filtered):,}")
    k2.metric("Median Rating", f"{df_filtered['Delivery_person_Ratings'].median():.2f}")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("### Distribution of Ratings")
        fig_rating = px.histogram(
            df_filtered,
            x="Delivery_person_Ratings",
            nbins=20,
            title="Delivery Person Ratings",
        )
        st.plotly_chart(fig_rating, width="stretch")
    with col2:
        st.markdown("### Ratings by City")
        fig_rating_city = px.box(
            df_filtered,
            x="City",
            y="Delivery_person_Ratings",
            title="Ratings by City",
        )
        st.plotly_chart(fig_rating_city, width="stretch")

    st.markdown("### Ratings by Operational Conditions")
    col3, col4 = st.columns(2)
    with col3:
        fig_rating_traf = px.box(
            df_filtered,
            x="Road_traffic_density",
            y="Delivery_person_Ratings",
            title="Ratings by Traffic Density",
        )
        st.plotly_chart(fig_rating_traf, width="stretch")
    with col4:
        fig_rating_weather = px.box(
            df_filtered,
            x="Weather_conditions",
            y="Delivery_person_Ratings",
            title="Ratings by Weather Conditions",
        )
        st.plotly_chart(fig_rating_weather, width="stretch")

    col5, col6 = st.columns(2)
    with col5:
        fig_rating_veh_cond = px.box(
            df_filtered,
            x="Vehicle_condition",
            y="Delivery_person_Ratings",
            title="Ratings by Vehicle Condition",
        )
        st.plotly_chart(fig_rating_veh_cond, width="stretch")
    with col6:
        fig_rating_veh_type = px.box(
            df_filtered,
            x="Type_of_vehicle",
            y="Delivery_person_Ratings",
            title="Ratings by Vehicle Type",
        )
        st.plotly_chart(fig_rating_veh_type, width="stretch")

    st.info(
        "Service quality is not uniform across all operating conditions. "
        "Ratings vary by city, traffic level, weather, vehicle condition, "
        "and vehicle type."
    )

    # --- Kruskal–Wallis + t-test section for Ratings ---
    with st.expander("Statistical Test – Kruskal–Wallis & T-test (Ratings)"):
        group_cols_rate = [
            "City",
            "Road_traffic_density",
            "Weather_conditions",
            "Vehicle_condition",
            "Type_of_vehicle",
        ]
        kw_rate = kruskal_summary(df_filtered, "Delivery_person_Ratings", group_cols_rate)

        # buat versi yang sudah dibulatkan 3 desimal
        kw_rate_round = kw_rate.copy()

        st.markdown("**Kruskal–Wallis test for Time_taken (min)**")
        st.dataframe(kw_rate_round)

        st.markdown(
            "Most p-values are **0.000**, which means "
            "**p < 0.05**. Delivery person ratings differ significantly across "
            "cities, traffic conditions, weather, vehicle condition, and "
            "vehicle type."
        )

        # Independent t-test: Festival vs Non-festival for ratings
        st.markdown("---")
        st.markdown("**Independent t-test: Festival vs Non-Festival (Ratings)**")

        fest_r = df_filtered[df_filtered["Festival"] == "Yes"]["Delivery_person_Ratings"].dropna()
        non_fest_r = df_filtered[df_filtered["Festival"] == "No"]["Delivery_person_Ratings"].dropna()

        if len(fest_r) > 1 and len(non_fest_r) > 1:
            t_stat_r, p_val_r = ttest_ind(fest_r, non_fest_r, equal_var=False)
            st.write(
                f"Median Rating (Festival) = {fest_r.median():.2f}, "
                f"Median Rating (Non-Festival) = {non_fest_r.median():.2f}"
            )
            st.write(f"p-value = {p_val_r:.3f}")

            st.markdown(
                "Because the p-value is **0.000** when rounded (that is, "
                "**p < 0.05**), ratings on festival days are "
                "significantly different from non-festival days."
            )
        else:
            st.warning("Not enough data to run t-test for Festival vs Non-Festival.")


# Page 4: Recommendations

else:
    st.title("Recommendations – Delivery Time & Service Quality")

    st.markdown(
        """
    ### Recommendations to Optimise Delivery Time and Service Quality

    1. **Balance capacity by time of day**  
       Adjust shifts and break times so more riders are already active before 
       the afternoon peak, to reduce long delivery times around midday.

    2. **Focus on high-risk locations**  
       Semi-Urban areas and Jam traffic segments show the longest delivery times. 
       Add riders, tighten delivery zones, or limit distance in these areas.

    3. **Use smart ETA and staffing rules**  
       Set different ETA targets and staffing rules by city, traffic level, 
       and time of day instead of using one standard for all conditions.

    4. **Improve vehicle condition**  
       Reduce the share of poor-condition vehicles through regular maintenance 
       and minimum standards, so deliveries become faster and more consistent.

    5. **Prepare playbooks for bad weather and festivals**  
       Define clear plans for foggy/cloudy days and festival periods, including 
       extra capacity, stricter batching, and proactive customer updates.

    6. **Monitor performance by segment**  
       Track delivery time and ratings by city, traffic, vehicle condition, 
       time of day, and festival status in this dashboard to detect problems 
       early and adjust capacity quickly.
    """
    )