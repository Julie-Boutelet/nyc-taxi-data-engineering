
# ============================================================
# NYC TAXI - DROP-OFF DEMAND ANALYTICS
# ============================================================

import streamlit as st

import matplotlib.pyplot as plt
import geopandas as gpd
import pandas as pd
import folium

from pyspark.sql import functions as F
from streamlit_folium import st_folium

from spark_config import get_spark


# ============================================================
# 0. PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="NYC Taxi - Drop-off Demand",
    page_icon="🚕",
    layout="wide"
)

st.title("🚕 NYC Taxi - Drop-off Demand Analytics")

st.markdown(
    """
    Explore NYC Yellow Taxi destination patterns,
    identify the most popular neighbourhoods and
    understand geographical demand distribution.
    """
)

st.divider()


# ============================================================
# 1. INITIALIZE SHARED SPARK SESSION
# ============================================================

@st.cache_resource
def initialize_spark():
    return get_spark()


try:
    spark = initialize_spark()
except Exception as e:
    st.error(f"Unable to initialize Spark: {e}")
    st.stop()


# ============================================================
# 2. LOAD AND AGGREGATE SILVER DATA
# ============================================================

@st.cache_data(show_spinner="Processing taxi demand data...")
def load_dropoff_data():

    silver_df = spark.read.parquet(
        "/app/data/silver/yellow_taxi"
    )

    dropoff_demand = (
        silver_df
        .filter(
            F.col("DOLocationID").isNotNull()
        )
        .groupBy("DOLocationID")
        .agg(
            F.count("*").alias("total_dropoffs")
        )
    )

    return dropoff_demand.toPandas()


try:
    dropoff_pd = load_dropoff_data()

except Exception as e:
    st.error(f"Unable to load taxi data: {e}")
    st.stop()


if dropoff_pd.empty:
    st.warning("No drop-off records were found.")
    st.stop()


# ============================================================
# 3. LOAD NYC TAXI ZONES
# ============================================================

@st.cache_data(show_spinner="Loading NYC geographical data...")
def load_taxi_zones():

    zones = gpd.read_file(
        "/app/data/raw/reference/taxi_zones/taxi_zones.shp"
    )

    zones = zones.to_crs(epsg=4326)

    return zones


try:
    zones = load_taxi_zones()

except Exception as e:
    st.error(f"Unable to load NYC taxi zones: {e}")
    st.stop()


# ============================================================
# 4. JOIN DEMAND AND GEOGRAPHICAL DATA
# ============================================================

dropoff_map = zones.merge(
    dropoff_pd,
    left_on="LocationID",
    right_on="DOLocationID",
    how="left"
)

dropoff_map["total_dropoffs"] = (
    dropoff_map["total_dropoffs"]
    .fillna(0)
    .astype(int)
)


# ============================================================
# 5. CALCULATE KEY PERFORMANCE INDICATORS
# ============================================================

total_dropoffs = int(
    dropoff_pd["total_dropoffs"].sum()
)

total_zones = int(
    dropoff_pd["DOLocationID"].nunique()
)

borough_demand = (
    dropoff_map
    .groupby("borough")["total_dropoffs"]
    .sum()
    .sort_values(ascending=False)
)

top_borough = borough_demand.idxmax()

top_borough_dropoffs = int(
    borough_demand.max()
)

# Calculate top neighbourhood

neighbourhood_demand = (
    dropoff_map
    .groupby(["zone", "borough"], as_index=False)
    ["total_dropoffs"]
    .sum()
    .sort_values(
        "total_dropoffs",
        ascending=False
    )
)

top_neighbourhood = neighbourhood_demand.iloc[0]

top_neighbourhood_name = top_neighbourhood["zone"]

top_neighbourhood_dropoffs = int(
    top_neighbourhood["total_dropoffs"]
)


# ============================================================
# 6. DISPLAY KPI CARDS
# ============================================================

st.subheader("Demand Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Drop-offs",
    f"{total_dropoffs:,}"
)

col2.metric(
    "Destination Zones",
    f"{total_zones:,}"
)

col3.metric(
    "Top Borough",
    str(top_borough).title()
)

col4.metric(
    "Top Neighbourhood",
    str(top_neighbourhood_name)
)

st.divider()


# ============================================================
# 7. TOP 10 DESTINATION NEIGHBOURHOODS
# ============================================================

st.subheader("🏆 Most Popular Destination Neighbourhoods")

st.caption(
    "The 10 neighbourhoods receiving the highest number "
    "of NYC Yellow Taxi drop-offs."
)

top_neighbourhoods = (
    neighbourhood_demand
    .head(10)
    .sort_values(
        "total_dropoffs",
        ascending=True
    )
    .copy()
)

fig, ax = plt.subplots(figsize=(12, 6))

bars = ax.barh(
    top_neighbourhoods["zone"].astype(str)
    + " — "
    + top_neighbourhoods["borough"].astype(str),
    top_neighbourhoods["total_dropoffs"],
    color="#2878B5",
    height=0.65
)

ax.bar_label(
    bars,
    labels=[
        f"{v:,.0f}"
        for v in top_neighbourhoods["total_dropoffs"]
    ],
    padding=5,
    fontsize=9
)

ax.set_title(
    "Top 10 NYC Taxi Destination Neighbourhoods",
    fontsize=15,
    fontweight="bold",
    pad=15
)

ax.set_xlabel(
    "Total Drop-offs",
    fontsize=11
)

ax.set_ylabel("Neighbourhood")

ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

ax.grid(
    axis="x",
    alpha=0.25
)

ax.set_axisbelow(True)

fig.tight_layout()

st.pyplot(fig)

plt.close(fig)


# ============================================================
# 8. BOROUGH DEMAND COMPARISON
# ============================================================

st.divider()

st.subheader("🏙️ Destination Demand by Borough")

st.caption(
    "Comparison of total taxi drop-offs across "
    "New York City's five boroughs."
)

borough_pdf = (
    borough_demand
    .reset_index()
    .sort_values(
        "total_dropoffs",
        ascending=True
    )
)

fig, ax = plt.subplots(figsize=(11, 5))

bars = ax.barh(
    borough_pdf["borough"].astype(str).str.title(),
    borough_pdf["total_dropoffs"],
    color="#E58B32",
    height=0.6
)

ax.bar_label(
    bars,
    labels=[
        f"{v:,.0f}"
        for v in borough_pdf["total_dropoffs"]
    ],
    padding=5,
    fontsize=10
)

ax.set_title(
    "NYC Taxi Drop-offs by Borough",
    fontsize=15,
    fontweight="bold",
    pad=15
)

ax.set_xlabel("Total Drop-offs")

ax.set_ylabel("Borough")

ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

ax.grid(
    axis="x",
    alpha=0.25
)

ax.set_axisbelow(True)

fig.tight_layout()

st.pyplot(fig)

plt.close(fig)


# ============================================================
# 9. BOROUGH SUMMARY
# ============================================================

st.subheader("Borough Performance")

borough_summary = borough_demand.reset_index()

borough_summary.columns = [
    "Borough",
    "Total Drop-offs"
]

borough_summary["Share of Total (%)"] = (
    borough_summary["Total Drop-offs"]
    / total_dropoffs
    * 100
).round(2)

st.dataframe(
    borough_summary,
    use_container_width=True,
    hide_index=True
)

st.success(
    f"The leading destination borough is "
    f"{str(top_borough).title()}, receiving "
    f"{top_borough_dropoffs:,} drop-offs."
)


# ============================================================
# 10. INTERACTIVE GEOGRAPHICAL DEMAND MAP
# ============================================================

st.divider()

st.subheader("🗺️ NYC Geographical Drop-off Demand")

st.caption(
    "Explore the geographical distribution of taxi "
    "destinations. Darker areas indicate higher demand."
)

m = folium.Map(
    location=[40.7128, -73.95],
    zoom_start=10,
    tiles="CartoDB positron"
)


# ============================================================
# 11. ADD CHOROPLETH
# ============================================================

folium.Choropleth(
    geo_data=dropoff_map.to_json(),

    data=dropoff_map,

    columns=[
        "LocationID",
        "total_dropoffs"
    ],

    key_on="feature.properties.LocationID",

    fill_color="YlOrRd",

    fill_opacity=0.75,

    line_opacity=0.35,

    legend_name="Total Taxi Drop-offs",

    nan_fill_color="lightgrey",

    name="Drop-off Demand"

).add_to(m)


# ============================================================
# 12. ADD INTERACTIVE TOOLTIPS
# ============================================================

folium.GeoJson(
    dropoff_map.to_json(),

    style_function=lambda feature: {
        "fillOpacity": 0,
        "color": "#333333",
        "weight": 0.5
    },

    tooltip=folium.GeoJsonTooltip(

        fields=[
            "zone",
            "borough",
            "total_dropoffs"
        ],

        aliases=[
            "Neighbourhood:",
            "Borough:",
            "Total Drop-offs:"
        ],

        localize=True,

        sticky=False

    )

).add_to(m)


# ============================================================
# 13. ADD DYNAMIC MAP TITLE
# ============================================================

title_html = f"""
<div style="
    position: fixed;
    top: 10px;
    left: 50%;
    transform: translateX(-50%);
    z-index: 9999;
    background-color: white;
    padding: 12px 25px;
    border-radius: 8px;
    box-shadow: 0 2px 6px rgba(0,0,0,0.3);
    text-align: center;
    min-width: 300px;
">

    <h3 style="margin: 0; color: #333;">
        NYC Taxi Destination Demand
    </h3>

    <p style="
        margin: 5px 0 0;
        color: #d62728;
        font-weight: bold;
    ">
        Leading Borough: {str(top_borough).title()}
    </p>

</div>
"""

m.get_root().html.add_child(
    folium.Element(title_html)
)


# ============================================================
# 14. MAP CONTROLS
# ============================================================

folium.LayerControl().add_to(m)


# ============================================================
# 15. DISPLAY MAP
# ============================================================

st_folium(
    m,
    width=None,
    height=700,
    use_container_width=True,
    returned_objects=[]
)


# ============================================================
# 16. DETAILED NEIGHBOURHOOD DATA
# ============================================================

st.divider()

with st.expander("Explore detailed destination data"):

    detailed_data = (
        neighbourhood_demand
        .rename(
            columns={
                "zone": "Neighbourhood",
                "borough": "Borough",
                "total_dropoffs": "Total Drop-offs"
            }
        )
    )

    st.dataframe(
        detailed_data,
        use_container_width=True,
        hide_index=True
    )


# ============================================================
# END OF DROP-OFF DEMAND ANALYTICS
# ============================================================
