 <h1 align="center">AWS Cost Waste Detection Tool</h1>

<p align="center">A serverless tool that emails a daily report of possible AWS waste.</p>

## Architecture

```mermaid
flowchart TD
    A[EventBridge Scheduler<br/>7 PM IST] --> B[AWS Lambda<br/>Python and boto3]
    B --> C[Unattached<br/>EBS volumes]
    B --> D[Unused<br/>Elastic IPs]
    B --> E[Low CPU EC2<br/>CloudWatch metrics]
    C --> F[Waste report]
    D --> F
    E --> F
    F --> G[Amazon SNS]
    G --> H[Email]
```

## What it checks

| Check | Condition |
|---|---|
| EBS volumes | Not attached to any instance |
| Elastic IPs | Not associated with any resource |
| EC2 instances | Running, with daily average CPU under 5% over the last 7 days |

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

## Sample report

```text
AWS waste report for ap-southeast-2

Unattached EBS volumes: 0

Unused Elastic IPs: 0

EC2 with daily average CPU under 5.0%: 1
  - i-xxxxxxxxxxxxxxxxx
```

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
