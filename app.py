import csv
import json
import os
from io import StringIO

import boto3

s3 = boto3.client("s3")
sns = boto3.client("sns")

REQUIRED_COLUMNS = [
    col.strip()
    for col in os.environ.get(
        "REQUIRED_COLUMNS",
        "order_id,customer_id,product_id,quantity,price,order_date",
    ).split(",")
    if col.strip()
]
SNS_TOPIC_ARN = os.environ.get("SNS_TOPIC_ARN")


def publish_alert(message: str) -> None:
    if SNS_TOPIC_ARN:
        sns.publish(
            TopicArn=SNS_TOPIC_ARN,
            Subject="ETL Data Quality Alert",
            Message=message,
        )


def lambda_handler(event, context):
    bucket = event.get("bucket")
    key = event.get("key")

    if not bucket or not key:
        raise ValueError("Event must contain bucket and key")

    response = s3.get_object(Bucket=bucket, Key=key)
    body = response["Body"].read().decode("utf-8")

    if not body.strip():
        message = f"Data quality failed: empty file s3://{bucket}/{key}"
        publish_alert(message)
        raise ValueError(message)

    reader = csv.DictReader(StringIO(body))
    headers = reader.fieldnames or []

    missing_columns = [col for col in REQUIRED_COLUMNS if col not in headers]
    if missing_columns:
        message = (
            f"Data quality failed: missing columns {missing_columns} "
            f"in s3://{bucket}/{key}"
        )
        publish_alert(message)
        raise ValueError(message)

    row_count = 0
    invalid_rows = 0
    critical_columns = ["order_id", "customer_id", "order_date"]

    for row in reader:
        row_count += 1
        if any(row.get(col) in [None, ""] for col in critical_columns):
            invalid_rows += 1

    if row_count == 0:
        message = f"Data quality failed: no records in s3://{bucket}/{key}"
        publish_alert(message)
        raise ValueError(message)

    if invalid_rows > 0:
        message = (
            f"Data quality failed: {invalid_rows} invalid rows found "
            f"in s3://{bucket}/{key}"
        )
        publish_alert(message)
        raise ValueError(message)

    return {
        "status": "PASSED",
        "bucket": bucket,
        "key": key,
        "row_count": row_count,
    }
