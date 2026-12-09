
# ============================================================
# NYC TAXI - REVENUE ANALYTICS
# ============================================================

import streamlit as st
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
import folium

from streamlit_folium import st_folium
from pyspark.sql import functions as F
from spark_config import get_spark


# ============================================================
# 0. PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="NYC Taxi - Revenue Analytics",
    page_icon="💰",
    layout="wide"
)

st.title("💰 NYC Taxi - Revenue Analytics")

st.markdown(
    """
    Analyse NYC Yellow Taxi revenue, fare performance,
    driver tips and geographical revenue distribution.
    """
)

st.divider()


# ============================================================
# 1. INITIALIZE SPARK
# ============================================================

@st.cache_resource
def initialize_spark():
    return get_spark()


try:
    spark = initialize_spark()

except Exception as e:
    st.error(f"Spark initialization failed: {e}")
    st.stop()


# ============================================================
# 2. LOAD AND AGGREGATE SILVER DATA
# ============================================================

@st.cache_data(show_spinner="Calculating taxi revenue...")
def load_revenue_data():

    df = spark.read.parquet(
        "/app/data/silver/yellow_taxi"
    )

    required_columns = [
        "total_amount",
        "fare_amount",
        "tip_amount",
        "tpep_pickup_datetime",
        "PULocationID"
    ]

    missing = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing:
        raise ValueError(
            f"Missing required columns: {missing}"
        )

    # Keep valid revenue-generating trips
    valid_df = (
        df
        .filter(
            F.col("total_amount").isNotNull()
            & (F.col("total_amount") > 0)
            & F.col("tpep_pickup_datetime").isNotNull()
        )
    )

    # Overall KPIs
    kpis = valid_df.agg(
        F.sum("total_amount").alias("total_revenue"),
        F.avg("total_amount").alias("avg_trip_amount"),
        F.avg("fare_amount").alias("avg_fare"),
        F.avg("tip_amount").alias("avg_tip"),
        F.sum("tip_amount").alias("total_tips"),
        F.count("*").alias("total_trips")
    ).first().asDict()

    # --------------------------------------------------------
    # DAILY REVENUE
    # --------------------------------------------------------

    daily = (
        valid_df
        .withColumn(
            "day",
            F.to_date("tpep_pickup_datetime")
        )
        .groupBy("day")
        .agg(
            F.sum("total_amount").alias("revenue"),
            F.count("*").alias("trips")
        )
        .orderBy("day")
        .toPandas()
    )

    # --------------------------------------------------------
    # REVENUE BY PICKUP ZONE
    # --------------------------------------------------------

    zone_revenue = (
        valid_df
        .filter(F.col("PULocationID").isNotNull())
        .groupBy("PULocationID")
        .agg(
            F.sum("total_amount").alias("revenue"),
            F.count("*").alias("trips")
        )
        .toPandas()
    )

    # --------------------------------------------------------
    # REVENUE COMPONENTS
    # --------------------------------------------------------

    component_columns = [
        "fare_amount",
        "tip_amount",
        "tolls_amount",
        "extra",
        "mta_tax",
        "improvement_surcharge",
        "congestion_surcharge",
        "airport_fee"
    ]

    available_components = [
        col for col in component_columns
        if col in valid_df.columns
    ]

    component_values = valid_df.agg(
        *[
            F.sum(col).alias(col)
            for col in available_components
        ]
    ).first().asDict()

    return (
        kpis,
        daily,
        zone_revenue,
        component_values
    )


try:
    (
        kpis,
        daily_revenue,
        zone_revenue,
        component_values
    ) = load_revenue_data()

except Exception as e:
    st.error(f"Revenue processing failed: {e}")
    st.stop()


if daily_revenue.empty:
    st.warning("No revenue data available.")
    st.stop()


# ============================================================
# 3. LOAD NYC TAXI ZONES
# ============================================================

@st.cache_data(show_spinner="Loading geographical information...")
def load_zones():

    zones = gpd.read_file(
        "/app/data/raw/reference/taxi_zones/taxi_zones.shp"
    )

    return zones[[
        "LocationID",
        "zone",
        "borough"
    ]]


try:
    zones = load_zones()

except Exception as e:
    st.error(f"Unable to load taxi zones: {e}")
    st.stop()


# ============================================================
# 4. PREPARE REVENUE DATA
# ============================================================

total_revenue = float(
    kpis["total_revenue"] or 0
)

total_trips = int(
    kpis["total_trips"] or 0
)

avg_trip_amount = float(
    kpis["avg_trip_amount"] or 0
)

avg_fare = float(
    kpis["avg_fare"] or 0
)

avg_tip = float(
    kpis["avg_tip"] or 0
)

total_tips = float(
    kpis["total_tips"] or 0
)

# Prepare daily revenue
daily_revenue["day"] = pd.to_datetime(
    daily_revenue["day"]
)

daily_revenue = daily_revenue.sort_values(
    "day"
)

# Join revenue with pickup geographical information
revenue_map = zones.merge(
    zone_revenue,
    left_on="LocationID",
    right_on="PULocationID",
    how="left"
)

revenue_map["revenue"] = (
    revenue_map["revenue"].fillna(0)
)

revenue_map["trips"] = (
    revenue_map["trips"].fillna(0)
)

# Revenue by borough
borough_revenue = (
    revenue_map
    .groupby("borough")["revenue"]
    .sum()
    .sort_values(ascending=False)
)

top_borough = borough_revenue.idxmax()

top_borough_revenue = float(
    borough_revenue.max()
)

# Revenue by neighbourhood
neighbourhood_revenue = (
    revenue_map
    .groupby(["zone", "borough"], as_index=False)
    ["revenue"]
    .sum()
    .sort_values(
        "revenue",
        ascending=False
    )
)


# ============================================================
# 5. KPI DASHBOARD
# ============================================================

st.subheader("Revenue Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Revenue",
    f"${total_revenue:,.0f}"
)

col2.metric(
    "Total Trips",
    f"{total_trips:,}"
)

col3.metric(
    "Average Trip Amount",
    f"${avg_trip_amount:.2f}"
)

col4.metric(
    "Average Tip",
    f"${avg_tip:.2f}"
)

st.divider()


# ============================================================
# 6. DAILY REVENUE EVOLUTION
# ============================================================

st.subheader("📈 Daily Revenue Evolution")

st.caption(
    "Daily passenger charges generated by NYC Yellow Taxi trips."
)

fig, ax = plt.subplots(figsize=(13, 5))

ax.plot(
    daily_revenue["day"],
    daily_revenue["revenue"],
    color="#2878B5",
    linewidth=1.8,
    marker="o",
    markersize=3
)

ax.fill_between(
    daily_revenue["day"],
    daily_revenue["revenue"],
    color="#2878B5",
    alpha=0.12
)

ax.set_title(
    "Daily Taxi Revenue",
    fontsize=15,
    fontweight="bold"
)

ax.set_ylabel("Revenue ($)")
ax.set_xlabel("Day")

ax.tick_params(
    axis="x",
    rotation=45
)

ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

ax.grid(alpha=0.25)

fig.tight_layout()

st.pyplot(fig)

plt.close(fig)


# ============================================================
# 7. REVENUE BY BOROUGH
# ============================================================

st.divider()

st.subheader("🏙️ Revenue by Pickup Borough")

st.caption(
    "Identify the boroughs generating the highest taxi revenue."
)

borough_pdf = (
    borough_revenue
    .reset_index()
    .sort_values("revenue", ascending=True)
)

fig, ax = plt.subplots(figsize=(11, 5))

bars = ax.barh(
    borough_pdf["borough"].astype(str).str.title(),
    borough_pdf["revenue"],
    color="#E58B32"
)

ax.bar_label(
    bars,
    labels=[
        f"${v:,.0f}"
        for v in borough_pdf["revenue"]
    ],
    padding=5
)

ax.set_title(
    "Taxi Revenue by Pickup Borough",
    fontsize=15,
    fontweight="bold"
)

ax.set_xlabel("Revenue ($)")

ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

ax.grid(axis="x", alpha=0.25)
ax.set_axisbelow(True)

fig.tight_layout()

st.pyplot(fig)

plt.close(fig)


# ============================================================
# 8. TOP 10 REVENUE-GENERATING NEIGHBOURHOODS
# ============================================================

st.divider()

st.subheader("🏆 Top 10 Revenue-Generating Neighbourhoods")

top_neighbourhoods = (
    neighbourhood_revenue
    .head(10)
    .sort_values("revenue", ascending=True)
    .copy()
)

fig, ax = plt.subplots(figsize=(12, 6))

bars = ax.barh(
    top_neighbourhoods["zone"].astype(str)
    + " — "
    + top_neighbourhoods["borough"].astype(str),
    top_neighbourhoods["revenue"],
    color="#36966F"
)

ax.bar_label(
    bars,
    labels=[
        f"${v:,.0f}"
        for v in top_neighbourhoods["revenue"]
    ],
    padding=5
)

ax.set_title(
    "Top 10 Pickup Neighbourhoods by Revenue",
    fontsize=15,
    fontweight="bold"
)

ax.set_xlabel("Revenue ($)")

ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

ax.grid(axis="x", alpha=0.25)
ax.set_axisbelow(True)

fig.tight_layout()

st.pyplot(fig)

plt.close(fig)


# ============================================================
# 9. REVENUE COMPOSITION
# ============================================================

st.divider()

st.subheader("💵 Revenue Composition")

st.caption(
    "Breakdown of the main passenger-charge components."
)

component_labels = {
    "fare_amount": "Base Fare",
    "tip_amount": "Tips",
    "tolls_amount": "Tolls",
    "extra": "Extra Charges",
    "mta_tax": "MTA Tax",
    "improvement_surcharge": "Improvement Surcharge",
    "congestion_surcharge": "Congestion Surcharge",
    "airport_fee": "Airport Fee"
}

composition = pd.DataFrame([
    {
        "Component": component_labels[col],
        "Amount": float(value or 0)
    }
    for col, value in component_values.items()
    if col in component_labels
    and value is not None
    and float(value) > 0
])

if not composition.empty:

    composition = composition.sort_values(
        "Amount",
        ascending=False
    )

    fig, ax = plt.subplots(figsize=(10, 5))

    bars = ax.barh(
        composition["Component"].iloc[::-1],
        composition["Amount"].iloc[::-1],
        color="#6C82B5"
    )

    ax.bar_label(
        bars,
        labels=[
            f"${v:,.0f}"
            for v in composition["Amount"].iloc[::-1]
        ],
        padding=5
    )

    ax.set_xlabel("Amount ($)")

    ax.set_title(
        "Revenue Components",
        fontsize=15,
        fontweight="bold"
    )

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    ax.grid(axis="x", alpha=0.25)
    ax.set_axisbelow(True)

    fig.tight_layout()

    st.pyplot(fig)

    plt.close(fig)

else:
    st.info("No revenue component data available.")


# ============================================================
# 10. REVENUE BY PICKUP LOCATION MAP
# ============================================================

st.divider()

st.subheader("🗺️ Geographical Revenue Distribution")

st.caption(
    "Explore where taxi trips generate the most revenue."
)

revenue_geo = gpd.read_file(
    "/app/data/raw/reference/taxi_zones/taxi_zones.shp"
).to_crs(epsg=4326)

revenue_geo = revenue_geo.merge(
    zone_revenue,
    left_on="LocationID",
    right_on="PULocationID",
    how="left"
)

revenue_geo["revenue"] = (
    revenue_geo["revenue"].fillna(0)
)

revenue_geo["trips"] = (
    revenue_geo["trips"].fillna(0)
)

m = folium.Map(
    location=[40.7128, -73.95],
    zoom_start=10,
    tiles="CartoDB positron"
)

folium.Choropleth(
    geo_data=revenue_geo.to_json(),
    data=revenue_geo,
    columns=[
        "LocationID",
        "revenue"
    ],
    key_on="feature.properties.LocationID",
    fill_color="YlGnBu",
    fill_opacity=0.75,
    line_opacity=0.3,
    legend_name="Total Revenue ($)",
    name="Revenue Distribution"
).add_to(m)

folium.GeoJson(
    revenue_geo.to_json(),

    style_function=lambda feature: {
        "fillOpacity": 0,
        "color": "black",
        "weight": 0.4
    },

    tooltip=folium.GeoJsonTooltip(
        fields=[
            "zone",
            "borough",
            "revenue",
            "trips"
        ],
        aliases=[
            "Neighbourhood:",
            "Borough:",
            "Revenue ($):",
            "Trips:"
        ],
        localize=True
    )

).add_to(m)

folium.LayerControl().add_to(m)

st_folium(
    m,
    width=None,
    height=650,
    use_container_width=True,
    returned_objects=[]
)


# ============================================================
# 11. BOROUGH REVENUE SUMMARY
# ============================================================

st.divider()

st.subheader("Revenue Performance Summary")

borough_summary = (
    borough_revenue
    .reset_index()
)

borough_summary.columns = [
    "Borough",
    "Revenue"
]

if total_revenue > 0:

    borough_summary["Revenue Share (%)"] = (
        borough_summary["Revenue"]
        / total_revenue
        * 100
    ).round(2)

else:
    borough_summary["Revenue Share (%)"] = 0.0

st.dataframe(
    borough_summary,
    use_container_width=True,
    hide_index=True
)

st.success(
    f"{str(top_borough).title()} is the leading pickup borough "
    f"with ${top_borough_revenue:,.0f} in passenger charges."
)


# ============================================================
# 12. DETAILED REVENUE DATA
# ============================================================

with st.expander("Explore detailed revenue data"):

    st.dataframe(
        neighbourhood_revenue.rename(
            columns={
                "zone": "Neighbourhood",
                "borough": "Borough",
                "revenue": "Revenue ($)"
            }
        ),
        use_container_width=True,
        hide_index=True
    )


# ============================================================
# END OF REVENUE ANALYTICS
# ============================================================
