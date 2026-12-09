
import streamlit as st

from spark_config import get_spark

st.set_page_config(
    page_title="Demand Prediction",
    layout="wide"
)

# Initialize Spark once
spark = get_spark()

st.title("Demand Prediction Application")

st.write("Welcome to the Demand Prediction Dashboard")
st.success("Spark is initialized successfully!")
