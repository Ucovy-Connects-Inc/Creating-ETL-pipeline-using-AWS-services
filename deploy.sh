#!/usr/bin/env bash
set -euo pipefail

PROJECT_NAME=${PROJECT_NAME:-medallion-etl}
ENVIRONMENT=${ENVIRONMENT:-dev}
REGION=${AWS_REGION:-us-east-1}
NOTIFICATION_EMAIL=${NOTIFICATION_EMAIL:?Set NOTIFICATION_EMAIL before running deploy.sh}
STACK_NAME="${PROJECT_NAME}-${ENVIRONMENT}"

aws cloudformation deploy \
  --template-file infra/template.yaml \
  --stack-name "$STACK_NAME" \
  --region "$REGION" \
  --capabilities CAPABILITY_NAMED_IAM \
  --parameter-overrides \
    ProjectName="$PROJECT_NAME" \
    Environment="$ENVIRONMENT" \
    NotificationEmail="$NOTIFICATION_EMAIL"

BUCKET_NAME=$(aws cloudformation describe-stacks \
  --stack-name "$STACK_NAME" \
  --region "$REGION" \
  --query "Stacks[0].Outputs[?OutputKey=='DataLakeBucketName'].OutputValue" \
  --output text)

aws s3 cp glue/jobs/bronze_to_silver.py "s3://${BUCKET_NAME}/scripts/bronze_to_silver.py"
aws s3 cp glue/jobs/silver_to_gold.py "s3://${BUCKET_NAME}/scripts/silver_to_gold.py"
aws s3 cp sample_data/sales_orders.csv "s3://${BUCKET_NAME}/bronze/raw/sales_orders.csv"

echo "Deployment completed. Confirm SNS email subscription before running Step Functions."
echo "Bucket: ${BUCKET_NAME}"
echo "Sample execution input: {\"bucket\":\"${BUCKET_NAME}\",\"key\":\"bronze/raw/sales_orders.csv\"}"
