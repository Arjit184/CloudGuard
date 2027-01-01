import boto3
from datetime import date, timedelta
from botocore.exceptions import ClientError

def get_aws_costs():

    session = boto3.Session(profile_name="cloudguard")

    ce = session.client("ce", region_name="us-east-1")

    today = date.today()
    start_date = today.replace(day=1)
    end_date = today + timedelta(days=1)

    response = ce.get_cost_and_usage(
        TimePeriod={
            "Start": start_date.isoformat(),
            "End": end_date.isoformat()
        },
        Granularity="MONTHLY",
        Metrics=["UnblendedCost"],
        GroupBy=[
            {
                "Type": "DIMENSION",
                "Key": "SERVICE"
            }
        ]
    )

    costs = {}

    for group in response["ResultsByTime"][0]["Groups"]:

        service = group["Keys"][0]

        cost = float(
            group["Metrics"]["UnblendedCost"]["Amount"]
        )

        if cost > 0:
            costs[service] = cost

    return costs

def analyze_costs(costs, budget):

    total_cost = sum(costs.values())

    highest_service = max(costs, key=costs.get)
    highest_cost = costs[highest_service]

    report = "CLOUDGUARD AWS COST REPORT\n"
    report += "==========================\n\n"

    report += f"Total AWS Cost: ${total_cost:.2f}\n"
    report += f"Budget: ${budget:.2f}\n"

    # Calculate how much of the budget has been used
    budget_usage = (total_cost / budget) * 100
    report += f"Budget Used: {budget_usage:.1f}%\n\n"

    report += "SERVICE-WISE BREAKDOWN\n"
    report += "----------------------\n"

    for service, cost in costs.items():
        report += f"{service}: ${cost:.2f}\n"

    report += "\nHIGHEST COST SERVICE\n"
    report += "--------------------\n"
    report += f"{highest_service}: ${highest_cost:.2f}\n\n"

    if total_cost >= budget:
        report += "STATUS: WARNING - Budget exceeded!\n"
    elif budget_usage >= 80:
        report += "STATUS: WARNING - Approaching budget limit!\n"
    else:
        report += "STATUS: Spending is within budget.\n"

    return report

budget = 5.00

try:
    costs = get_aws_costs()

    if costs:
        report = analyze_costs(costs, budget)
        print(report)
    else:
        print("No AWS costs found for the current month.")

except ClientError as error:
    print("Unable to retrieve AWS cost data.")
    print(error)


