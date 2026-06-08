import sys
from awsglue.utils import getResolvedOptions
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, current_timestamp, to_date

args = getResolvedOptions(sys.argv, ["JOB_NAME", "SOURCE_BUCKET", "SOURCE_KEY", "TARGET_BUCKET"])

source_bucket = args["SOURCE_BUCKET"]
source_key = args["SOURCE_KEY"]
target_bucket = args["TARGET_BUCKET"]

spark = SparkSession.builder.appName(args["JOB_NAME"]).getOrCreate()

source_path = f"s3://{source_bucket}/{source_key}"
silver_path = f"s3://{target_bucket}/silver/cleaned/sales/"

raw_df = (
    spark.read.option("header", "true")
    .option("inferSchema", "true")
    .csv(source_path)
)

clean_df = (
    raw_df.dropDuplicates(["order_id"])
    .filter(col("order_id").isNotNull())
    .filter(col("customer_id").isNotNull())
    .filter(col("order_date").isNotNull())
    .withColumn("quantity", col("quantity").cast("int"))
    .withColumn("price", col("price").cast("double"))
    .withColumn("order_date", to_date(col("order_date"), "yyyy-MM-dd"))
    .withColumn("total_amount", col("quantity") * col("price"))
    .withColumn("processed_timestamp", current_timestamp())
)

(
    clean_df.write.mode("overwrite")
    .partitionBy("order_date")
    .parquet(silver_path)
)
