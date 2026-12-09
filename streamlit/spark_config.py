
import streamlit as st
from pyspark.sql import SparkSession


@st.cache_resource
def get_spark():

    spark = (
        SparkSession.builder
        .appName("Demand Prediction")
        .master("local[*]")
        .config("spark.sql.shuffle.partitions", "4")
        .getOrCreate()
    )

    return spark
