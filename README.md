# AWS Serverless Medallion ETL Pipeline

This story implements an end-to-end serverless ETL pipeline on AWS using Medallion Architecture.

## Architecture

Raw source files are stored in the Bronze layer. A Lambda function performs data quality checks. AWS Glue Spark jobs clean, deduplicate, transform, and convert data into Parquet format in the Silver layer. A second Glue job aggregates business metrics into the Gold layer. Glue Crawler catalogs the Gold data, and Athena can query the curated output. Step Functions orchestrates the complete workflow and SNS sends success/failure alerts.

## AWS Services Used

- Amazon S3
- AWS Lambda
- AWS Glue Spark Jobs
- AWS Glue Crawler
- AWS Glue Data Catalog
- Amazon Athena
- Amazon SNS
- AWS Step Functions
- AWS CloudFormation

## Repository Structure

```text
infra/template.yaml                 CloudFormation infrastructure
lambda/data_quality/app.py           Lambda data quality validation
// glue/jobs/bronze_to_silver.py      Bronze to Silver Spark job
glue/jobs/silver_to_gold.py          Silver to Gold aggregation Spark job
stepfunctions/state_machine.json     Step Functions reference definition
sample_data/sales_orders.csv         Test input file
docs/athena_queries.sql              Athena validation queries
deploy.sh                            Deployment helper script
```

## Deployment

```bash
export AWS_REGION=us-east-1
export NOTIFICATION_EMAIL=your-email@example.com
export PROJECT_NAME=medallion-etl
export ENVIRONMENT=dev

./deploy.sh
```

After deployment, confirm the SNS subscription email.

## Step Functions Test Input

Use this input when starting the state machine execution:

```json
{
  "bucket": "<bucket-name-from-cloudformation-output>",
  "key": "bronze/raw/sales_orders.csv"
}
```

## Data Quality Rules

The Lambda validation checks:

- File exists in S3
- File is not empty
- Required columns are available
- Critical fields are not null
- At least one valid record exists

Required columns:

```text
order_id, customer_id, product_id, quantity, price, order_date
```

## Transformation Rules

Bronze to Silver:

- Reads raw CSV from `bronze/raw/`
- Removes duplicate orders using `order_id`
- Removes invalid critical records
- Casts numeric fields
- Calculates `total_amount`
- Converts output to Parquet
- Writes to `silver/cleaned/sales/`

Silver to Gold:

- Reads cleaned Parquet data
- Aggregates by customer
- Calculates total orders, total spent, and total quantity
- Writes reporting output to `gold/aggregated/customer_sales_summary/`

## Athena Validation

After the Glue Crawler completes, run queries from:

```text
docs/athena_queries.sql
```

## PR Summary

Implemented an end-to-end serverless Medallion ETL pipeline using AWS S3, Lambda, Glue Spark, Glue Crawler, Athena, SNS, and Step Functions.

## PR Testing Evidence

- CloudFormation template added for infrastructure provisioning
- Lambda validation logic added for raw file checks
- Glue Spark jobs added for Silver and Gold processing
- Sample data added for local pipeline validation
- Athena SQL added for final Gold layer verification
- Deployment helper script added

## Notes

Glue job script locations are uploaded to S3 by `deploy.sh`. If the scripts are changed later, rerun the upload commands or rerun `deploy.sh`.
