## Summary

Implemented an end-to-end serverless ETL pipeline using AWS Medallion Architecture with Bronze, Silver, and Gold layers.

## Changes Made

- Added CloudFormation template to provision S3, Lambda, Glue jobs, Glue Crawler, SNS, IAM roles, and Step Functions
- Added Lambda data quality validation for raw files
- Added Glue PySpark job for Bronze to Silver cleaning, deduplication, and Parquet conversion
- Added Glue PySpark job for Silver to Gold aggregation
- Added sample sales data for pipeline validation
- Added Athena queries to verify Gold layer output
- Added deployment script and README documentation

## Testing

- Validated sample input schema with required columns
- Added sample CSV with duplicate records to test deduplication
- Added Athena validation queries for Gold layer verification
- Step Functions flow includes success and failure notification paths

## Notes

SNS email subscription must be confirmed before alerts are received.
