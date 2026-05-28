import sys
from awsglue.utils import getResolvedOptions
from pyspark.sql import SparkSession
from pyspark.sql.functions import countDistinct, current_timestamp, round, sum as spark_sum

args = getResolvedOptions(sys.argv, ["JOB_NAME", "SOURCE_BUCKET", "TARGET_BUCKET"])

source_bucket = args["SOURCE_BUCKET"]
target_bucket = args["TARGET_BUCKET"]

spark = SparkSession.builder.appName(args["JOB_NAME"]).getOrCreate()

silver_path = f"s3://{source_bucket}/silver/cleaned/sales/"
gold_path = f"s3://{target_bucket}/gold/aggregated/customer_sales_summary/"

silver_df = spark.read.parquet(silver_path)

gold_df = (
    silver_df.groupBy("customer_id")
    .agg(
        countDistinct("order_id").alias("total_orders"),
        round(spark_sum("total_amount"), 2).alias("total_spent"),
        spark_sum("quantity").alias("total_quantity"),
    )
    .withColumn("aggregated_timestamp", current_timestamp())
)

(
    gold_df.write.mode("overwrite")
    .parquet(gold_path)
)
