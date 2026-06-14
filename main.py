import os
import csv
import logging
import requests

from dotenv import load_dotenv
from datetime import datetime, timedelta, timezone
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# Load environment variables
load_dotenv()

SLACK_WEBHOOK_URL = os.getenv("SLACK_WEBHOOK_URL")
REPO_OWNER = os.getenv("REPO_OWNER")
REPO_NAME = os.getenv("REPO_NAME")

# Logging setup
logging.basicConfig(
    filename="monitor.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# Retry setup
session = requests.Session()

retry_strategy = Retry(
    total=3,
    backoff_factor=1,
    status_forcelist=[500, 502, 503, 504]
)

adapter = HTTPAdapter(max_retries=retry_strategy)

session.mount("https://", adapter)
session.mount("http://", adapter)


def fetch_issues():
    """
    Fetch issues from GitHub API
    """

    url = (
        f"https://api.github.com/repos/"
        f"{REPO_OWNER}/{REPO_NAME}/issues"
    )

    response = session.get(
        url,
        timeout=30
    )

    response.raise_for_status()

    return response.json()


def transform_data(issues):
    """
    Calculate required metrics
    """

    now = datetime.now(timezone.utc)

    last_24_hours = now - timedelta(hours=24)

    total_open_issues = len(issues)

    recent_issues_count = 0
    bug_count = 0
    high_priority_count = 0
    new_bug_issues = 0

    for issue in issues:

        created = datetime.fromisoformat(
            issue["created_at"].replace("Z", "+00:00")
        )

        labels = [
            label["name"].lower()
            for label in issue["labels"]
        ]

        if created >= last_24_hours:
            recent_issues_count += 1

        if "bug" in labels:
            bug_count += 1

            if created >= last_24_hours:
                new_bug_issues += 1

        if (
            "critical" in labels
            or "high-priority" in labels
        ):
            high_priority_count += 1

    recent_issues = sorted(
        issues,
        key=lambda x: x["created_at"],
        reverse=True
    )[:5]

    return {
        "total_open_issues": total_open_issues,
        "recent_issues_count": recent_issues_count,
        "bug_count": bug_count,
        "high_priority_count": high_priority_count,
        "new_bug_issues": new_bug_issues,
        "recent_issues": recent_issues
    }


def save_csv(metrics):
    """
    Save metrics to CSV
    """

    with open(
        "issues_report.csv",
        "a",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.writer(file)

        writer.writerow([
            "Open Issues",
            "New Issues (24h)",
            "Bug Issues",
            "High Priority Issues"
        ])

        writer.writerow([
            metrics["total_open_issues"],
            metrics["recent_issues_count"],
            metrics["bug_count"],
            metrics["high_priority_count"]
        ])


def send_slack_message(metrics):
    """
    Send Slack alert
    """

    alert = (
        metrics["high_priority_count"] >= 3
        or
        metrics["new_bug_issues"] >= 10
    )

    icon = "🚨" if alert else "✅"

    message = f"""
{icon} GitHub Issue Monitor

Repository: {REPO_OWNER}/{REPO_NAME}

Open Issues: {metrics['total_open_issues']}
New Issues (24h): {metrics['recent_issues_count']}
Bug Issues: {metrics['bug_count']}
High Priority Issues: {metrics['high_priority_count']}

Recent Issues:
"""

    for issue in metrics["recent_issues"]:
        message += f"\n- {issue['title']}"

    payload = {
        "text": message
    }

    response = requests.post(
        SLACK_WEBHOOK_URL,
        json=payload,
        timeout=30
    )

    response.raise_for_status()


def main():

    try:

        logging.info("Script started")

        issues = fetch_issues()

        metrics = transform_data(issues)

        save_csv(metrics)

        send_slack_message(metrics)

        logging.info("Script completed successfully")

        print("Success!")
        print("Slack notification sent.")
        print("CSV file generated.")

    except Exception as error:

        logging.error(str(error))

        print("Error occurred:")
        print(error)


if __name__ == "__main__":
    main()