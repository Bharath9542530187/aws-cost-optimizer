 # AWS Cost Waste Detection Tool #

A serverless tool that emails a daily report of possible AWS waste.

## What it checks
- Unattached EBS volumes
- Unused Elastic IPs
- Running EC2 instances with daily average CPU under 5% over 7 days

It only reports. It does not stop or delete anything.

## Architecture
```mermaid
flowchart TD
    A[EventBridge Scheduler: 7 PM IST] --> B[AWS Lambda starts]
    B --> C[Check unattached EBS volumes]
    C --> D[Check unused Elastic IPs]
    D --> E[Check low CPU EC2 instances]
    E --> F[Build waste report]
    F --> G[Amazon SNS]
    G --> H[Email]
```

## Tools used
Python (boto3), AWS Lambda, Amazon EventBridge Scheduler, Amazon SNS,
AWS IAM, Amazon CloudWatch, Git and GitHub

## Setup
1. Create an SNS topic and confirm an email subscription.
2. Create a Python Lambda function with `src/waste_report.py`.
   Set the handler to `waste_report.lambda_handler`, or paste the code
   into `lambda_function.py`.
3. Add the environment variable `TOPIC_ARN` and set the timeout to 1 minute.
4. Give the role AmazonEC2ReadOnlyAccess, CloudWatchReadOnlyAccess,
   AWSLambdaBasicExecutionRole and `sns:Publish` on the topic.
5. Create an EventBridge schedule with cron `0 19 * * ? *`
   (time zone Asia/Kolkata).
