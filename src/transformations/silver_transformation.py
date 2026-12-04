
from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col,
    when,
    lit,
    min,
    max,
    sum as spark_sum
)


# ============================================================
# 1. CONFIGURATION
# ============================================================

BRONZE_PATH = "/app/data/bronze/yellow_taxi"
SILVER_PATH = "/app/data/silver/yellow_taxi"

APP_NAME = "NYC Taxi - Silver Transformation"


# ============================================================
# 2. CREATE SPARK SESSION
# ============================================================

def create_spark_session():

    spark = (
        SparkSession.builder
        .appName(APP_NAME)
        .getOrCreate()
    )

    return spark


# ============================================================
# 3. LOAD BRONZE DATA
# ============================================================

def load_bronze(spark):

    print("\n========== LOADING BRONZE DATA ==========")

    df_bronze = spark.read.parquet(BRONZE_PATH)

    print("Bronze records:", df_bronze.count())

    return df_bronze


# ============================================================
# 4. FILTER JANUARY 2024
# ============================================================

def filter_period(df):

    print("\n========== FILTERING JANUARY 2024 ==========")

    before = df.count()

    jan_start = lit("2024-01-01 00:00:00").cast("timestamp_ntz")
    feb_start = lit("2024-02-01 00:00:00").cast("timestamp_ntz")

    df = df.filter(
        (col("tpep_pickup_datetime") >= jan_start) &
        (col("tpep_pickup_datetime") < feb_start)
    )

    after = df.count()

    print("Records before:", before)
    print("Records outside January removed:", before - after)
    print("Records remaining:", after)

    return df


# ============================================================
# 5. REMOVE INVALID TRIP TIMESTAMPS
# ============================================================

def clean_timestamps(df):

    print("\n========== CLEANING TRIP TIMESTAMPS ==========")

    before = df.count()

    df = df.filter(
        col("tpep_pickup_datetime").isNotNull() &
        col("tpep_dropoff_datetime").isNotNull() &
        (
            col("tpep_dropoff_datetime") >
            col("tpep_pickup_datetime")
        )
    )

    after = df.count()

    print("Records before:", before)
    print("Invalid timestamp records removed:", before - after)
    print("Records remaining:", after)

    return df


# ============================================================
# 6. CLEAN PASSENGER COUNT
# ============================================================

def clean_passenger_count(df):

    print("\n========== CLEANING PASSENGER COUNT ==========")

    before = df.count()

    # Replace NULL and zero with median = 1
    df = df.withColumn(
        "passenger_count",
        when(
            col("passenger_count").isNull() |
            (col("passenger_count") == 0),
            1
        ).otherwise(col("passenger_count"))
    )

    # Remove negative passenger counts
    df = df.filter(
        col("passenger_count") > 0
    )

    after = df.count()

    print("Records before:", before)
    print("Negative passenger records removed:", before - after)
    print("Records remaining:", after)

    return df


# ============================================================
# 7. HANDLE OTHER MISSING VALUES
# ============================================================

def handle_missing_values(df):

    print("\n========== HANDLING MISSING VALUES ==========")

    df = df.fillna({
        "RatecodeID": 1,
        "store_and_fwd_flag": "N",
        "congestion_surcharge": 0.0,
        "Airport_fee": 0.0
    })

    print("Missing values handled.")

    return df


# ============================================================
# 8. VALIDATE TRIP DISTANCE
# ============================================================

def validate_trip_distance(df):

    print("\n========== VALIDATING TRIP DISTANCE ==========")

    before = df.count()

    df = df.filter(
        col("trip_distance") >= 0
    )

    after = df.count()

    print("Records before:", before)
    print("Invalid distances removed:", before - after)
    print("Records remaining:", after)

    return df


# ============================================================
# 9. REMOVE EXACT DUPLICATES
# ============================================================

def remove_duplicates(df):

    print("\n========== REMOVING DUPLICATES ==========")

    before = df.count()

    df = df.dropDuplicates()

    after = df.count()

    print("Duplicates removed:", before - after)
    print("Records remaining:", after)

    return df


# ============================================================
# 10. FLAG FINANCIAL ANOMALIES
# ============================================================

def flag_financial_anomalies(df):

    print("\n========== FLAGGING FINANCIAL ANOMALIES ==========")

    df = df.withColumn(
        "has_negative_amount",
        when(
            (col("fare_amount") < 0) |
            (col("total_amount") < 0),
            True
        ).otherwise(False)
    )

    anomaly_count = df.filter(
        col("has_negative_amount")
    ).count()

    print("Negative fare/total records:", anomaly_count)
    print("These records are retained for investigation.")

    return df


# ============================================================
# 11. FINAL DATA QUALITY CHECKS
# ============================================================

def validate_data(df):

    print("\n========== FINAL DATA QUALITY CHECKS ==========")

    print("Final Silver row count:", df.count())

    print("\nPickup date range:")

    df.select(
        min("tpep_pickup_datetime").alias("min_pickup"),
        max("tpep_pickup_datetime").alias("max_pickup")
    ).show(truncate=False)

    print("\nPassenger count distribution:")

    df.groupBy("passenger_count") \
        .count() \
        .orderBy("passenger_count") \
        .show()

    print("\nRemaining invalid timestamps:")

    invalid_count = df.filter(
        col("tpep_dropoff_datetime") <=
        col("tpep_pickup_datetime")
    ).count()

    print(invalid_count)

    print("\nRemaining missing values:")

    df.select([
        spark_sum(
            when(col(c).isNull(), 1).otherwise(0)
        ).alias(c)
        for c in df.columns
    ]).show(truncate=False)

    print("\nFinal schema:")

    df.printSchema()


# ============================================================
# 12. SAVE SILVER DATA AS PARQUET
# ============================================================

def save_silver(df):

    print("\n========== SAVING SILVER DATA ==========")

    (
        df.write
        .mode("overwrite")
        .parquet(SILVER_PATH)
    )

    print("Silver dataset successfully saved.")
    print("Output path:", SILVER_PATH)


# ============================================================
# 13. MAIN PIPELINE
# ============================================================

def main():

    spark = create_spark_session()

    try:

        # Step 1: Load Bronze
        df_silver = load_bronze(spark)

        # Step 2: Filter January 2024
        df_silver = filter_period(df_silver)

        # Step 3: Clean invalid timestamps
        df_silver = clean_timestamps(df_silver)

        # Step 4: Clean passenger count
        df_silver = clean_passenger_count(df_silver)

        # Step 5: Handle missing values
        df_silver = handle_missing_values(df_silver)

        # Step 6: Validate trip distance
        df_silver = validate_trip_distance(df_silver)

        # Step 7: Remove duplicates
        df_silver = remove_duplicates(df_silver)

        # Step 8: Flag financial anomalies
        df_silver = flag_financial_anomalies(df_silver)

        # Step 9: Final quality checks
        validate_data(df_silver)

        # Step 10: Save Silver
        save_silver(df_silver)

    finally:

        spark.stop()


# ============================================================
# 14. EXECUTE PIPELINE
# ============================================================

if __name__ == "__main__":
    main()
