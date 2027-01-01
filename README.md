# CloudGuard — AWS Cost Monitoring & Alerting System

CloudGuard is a serverless AWS cost monitoring and reporting system that provides automated visibility into AWS spending.

The project combines threshold-based billing alerts with automated service-wise cost analysis to help detect unexpected cloud expenditure.

## Architecture
![CloudGuard Architecture](docs/architecture.png)
CloudGuard uses two independent pipelines.

### Weekly Cost Analysis

EventBridge Scheduler → AWS Lambda → Cost Explorer → Cost Analysis → Amazon SNS → Email

Every Monday at 9:00 AM IST, Amazon EventBridge Scheduler invokes the CloudGuard Lambda function.

The Lambda function retrieves month-to-date AWS costs using the AWS Cost Explorer API, groups spending by AWS service, calculates budget utilization, identifies the highest-cost service, and generates a cost report.

The report is published to Amazon SNS and delivered through email.

### Billing Alert

AWS Billing → CloudWatch → CloudWatch Alarm → Amazon SNS → Email

Amazon CloudWatch monitors the `EstimatedCharges` billing metric. When estimated charges reach or exceed the configured $5 threshold, the CloudWatch alarm enters the ALARM state and publishes a notification to SNS.

## AWS Services Used

- **AWS Lambda** — Runs the cost-analysis logic without managing servers.
- **AWS Cost Explorer** — Provides cost and usage information.
- **Amazon CloudWatch** — Monitors the EstimatedCharges billing metric.
- **CloudWatch Logs** — Stores Lambda execution logs.
- **Amazon SNS** — Sends cost reports and billing alerts through email.
- **Amazon EventBridge Scheduler** — Automatically invokes the Lambda function every week.
- **AWS IAM** — Provides least-privilege permissions to Lambda and EventBridge.
- **AWS Budgets** — Provides an additional monthly spending safeguard.

## Cost Analysis

CloudGuard uses the Cost Explorer `GetCostAndUsage` API to retrieve month-to-date AWS expenditure grouped by service.

The Lambda function calculates:

- Total AWS expenditure
- Service-wise expenditure
- Highest-cost AWS service
- Monthly budget utilization
- Current budget status

CloudGuard classifies spending as:

- **Within Budget** — below 80%
- **Approaching Limit** — 80% to 99.99%
- **Budget Exceeded** — 100% or above

## Security

CloudGuard follows the principle of least privilege.

The Lambda execution role receives only the permissions required to read Cost Explorer information, publish to the CloudGuard SNS topic, and write execution logs.

EventBridge Scheduler uses a separate execution role that allows it to invoke the Lambda function.

AWS credentials are never stored in the source code.

Configuration values such as the SNS topic ARN and monthly budget are stored using Lambda environment variables.

## Error Handling

CloudGuard handles AWS API errors gracefully.

For example, when Cost Explorer data is not yet available for a newly activated AWS account, the application handles the `DataUnavailableException` instead of crashing.

Unexpected AWS API and application errors are recorded through CloudWatch Logs.

## Technologies

- Python
- Boto3
- AWS Lambda
- AWS Cost Explorer
- Amazon CloudWatch
- Amazon SNS
- Amazon EventBridge Scheduler
- AWS IAM
- AWS Budgets

## Future Improvements

- Cost anomaly detection
- Month-end cost forecasting
- Daily and weekly spending comparisons
- Multi-account AWS monitoring
- Slack/Teams notifications
- Cost visualization dashboard
- Infrastructure as Code using Terraform

## Project Status

Core CloudGuard functionality has been implemented, including automated Lambda execution, Cost Explorer integration, CloudWatch billing monitoring, SNS email delivery, IAM permissions, and EventBridge scheduling.

Cost Explorer data for newly activated AWS accounts may require additional time before billing information becomes available.
