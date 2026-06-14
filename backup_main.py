from dotenv import load_dotenv
import os
import requests
from datetime import datetime, timedelta, timezone

load_dotenv()

webhook = os.getenv("SLACK_WEBHOOK_URL")
owner = os.getenv("REPO_OWNER")
repo = os.getenv("REPO_NAME")

url = f"https://api.github.com/repos/{owner}/{repo}/issues"

response = requests.get(url)

issues = response.json()

total_open_issues = len(issues)

now = datetime.now(timezone.utc)
last_24_hours = now - timedelta(hours=24)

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

alert = (
    high_priority_count >= 3
    or
    new_bug_issues >= 10
)

icon = "🚨" if alert else "✅"

message = f"""
{icon} GitHub Issue Monitor

Repository: {owner}/{repo}

Open Issues: {total_open_issues}
New Issues (24h): {recent_issues_count}
Bug Issues: {bug_count}
High Priority Issues: {high_priority_count}

Recent Issues:
"""

for issue in recent_issues:
    message += f"\n- {issue['title']}"

payload = {
    "text": message
}

slack_response = requests.post(
    webhook,
    json=payload
)

print("Slack Status:", slack_response.status_code)