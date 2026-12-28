 # AWS Cost Waste Detection Tool

A serverless tool that emails a daily report of possible AWS waste.

## Architecture

```text
EventBridge Scheduler (7 PM IST)
  |
  v
AWS Lambda (Python, boto3)
  |-- checks unattached EBS volumes
  |-- checks unused Elastic IPs
  |-- checks low-CPU EC2 instances (CloudWatch)
  |
  v
Amazon SNS
  |
  v
Email report
```

## What it checks

- EBS volumes not attached to any instance
- Elastic IPs not associated with any resource
- Running EC2 instances with daily average CPU under 5% over the last 7 days

It only reports. It does not stop or delete anything.

## Tools used

- Python (boto3)
- AWS Lambda
- Amazon EventBridge Scheduler
- Amazon SNS
- Amazon CloudWatch
- AWS IAM
- Amazon EC2, EBS and Elastic IP
- Git and GitHub

## Setup

1. Create an SNS topic and confirm an email subscription.
2. Create a Python Lambda function and paste `src/waste_report.py`
   into `lambda_function.py`.
3. Add the environment variable `TOPIC_ARN` and set the timeout to 1 minute.
4. Give the Lambda role `AmazonEC2ReadOnlyAccess`,
   `CloudWatchReadOnlyAccess`, `AWSLambdaBasicExecutionRole`
   and `sns:Publish` on the topic.
5. Create an EventBridge schedule with cron `0 19 * * ? *`
   (time zone Asia/Kolkata).
