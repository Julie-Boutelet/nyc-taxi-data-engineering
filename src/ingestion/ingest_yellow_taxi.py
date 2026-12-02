
from pyspark.sql import SparkSession

def main():
    spark = (
        SparkSession.builder
        .appName("NYC-Taxi-Ingestion")
        .getOrCreate()
    )

    # Read raw data
    input_path = "data/raw/yellow_tripdata_2024-01.parquet"

    df = spark.read.parquet(input_path)

    # Basic inspection
    print("Number of rows:", df.count())
    print("Number of columns:", len(df.columns))

    df.printSchema()
    df.show(5, truncate=False)

    # Write Bronze data
    output_path = "data/bronze/yellow_taxi"

    df.write \
        .mode("overwrite") \
        .parquet(output_path)

    print("Bronze ingestion completed!")

    spark.stop()


if __name__ == "__main__":
    main()
