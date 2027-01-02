 # AWS Cost Waste Detection Tool.

A serverless tool that emails a daily report of possible AWS waste.

## Architecture


```mermaid
flowchart TD
    A[EventBridge Scheduler<br/>7 PM IST] --> B[AWS Lambda<br/>Python]
    B --> C[Check unattached<br/>EBS volumes]
    C --> D[Check unused<br/>Elastic IPs]
    D --> E[Check low CPU<br/>EC2 instances]
    E --> F[Build waste report]
    F --> G[Amazon SNS]
    G --> H[Email report]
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
