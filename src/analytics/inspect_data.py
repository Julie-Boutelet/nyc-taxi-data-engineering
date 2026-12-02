from pyspark.sql import SparkSession

# 1. Initialize Spark
spark = (
    SparkSession.builder
    .appName("NYC-Taxi-Data-Engineering")
    .master("local[*]")
    .config("spark.sql.shuffle.partitions", "4")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("WARN")

# 2. Read NYC Taxi dataset
file_path = "data/raw/yellow_tripdata_2024-01.parquet"

df = spark.read.parquet(file_path)

# 3. Inspect dataset
print("========== SCHEMA ==========")
df.printSchema()

print("========== FIRST RECORDS ==========")
df.show(10, truncate=False)

# 4. Dataset statistics
print("========== TOTAL ROWS ==========")
print(f"Total records: {df.count()}")

print("========== COLUMNS ==========")
print(df.columns)

# 5. Stop Spark
spark.stop()
