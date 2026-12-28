 """Report possible AWS waste in one region and email it through SNS."""
import os
from datetime import datetime, timedelta, timezone

import boto3

CPU_LIMIT = 5.0  # percent
DAYS = 7


def unattached_volumes(ec2):
    pages = ec2.get_paginator("describe_volumes").paginate(
        Filters=[{"Name": "status", "Values": ["available"]}]
    )
    return [f"{v['VolumeId']} ({v['Size']} GiB)" for p in pages for v in p["Volumes"]]


def unused_ips(ec2):
    addresses = ec2.describe_addresses()["Addresses"]
    return [a["PublicIp"] for a in addresses if "AssociationId" not in a]


def idle_instances(ec2, cloudwatch):
    end = datetime.now(timezone.utc)
    start = end - timedelta(days=DAYS)
    pages = ec2.get_paginator("describe_instances").paginate(
        Filters=[{"Name": "instance-state-name", "Values": ["running"]}]
    )
    idle = []
    for page in pages:
        for reservation in page["Reservations"]:
            for instance in reservation["Instances"]:
                # Skip instances too new to judge
                if instance["LaunchTime"] > start:
                    continue
                points = cloudwatch.get_metric_statistics(
                    Namespace="AWS/EC2",
                    MetricName="CPUUtilization",
                    Dimensions=[{"Name": "InstanceId", "Value": instance["InstanceId"]}],
                    StartTime=start,
                    EndTime=end,
                    Period=86400,
                    Statistics=["Average"],
                )["Datapoints"]
                if points and max(p["Average"] for p in points) < CPU_LIMIT:
                    idle.append(instance["InstanceId"])
    return idle


def build_report():
    ec2 = boto3.client("ec2")
    cloudwatch = boto3.client("cloudwatch")
    sections = {
        "Unattached EBS volumes": unattached_volumes(ec2),
        "Unused Elastic IPs": unused_ips(ec2),
        f"EC2 with daily average CPU under {CPU_LIMIT}%": idle_instances(ec2, cloudwatch),
    }
    lines = [f"AWS waste report for {ec2.meta.region_name}"]
    for title, items in sections.items():
        lines.append(f"\n{title}: {len(items)}")
        lines.extend(f"  - {item}" for item in items)
    return "\n".join(lines)


def lambda_handler(event, context):
    report = build_report()
    boto3.client("sns").publish(
        TopicArn=os.environ["TOPIC_ARN"],
        Subject="AWS waste report",
        Message=report,
    )
    return report


if __name__ == "__main__":
    print(build_report())