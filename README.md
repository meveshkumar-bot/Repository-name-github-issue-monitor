# GitHub Issue Monitor & Slack Alerting

## Overview

This project monitors GitHub issues from the Microsoft VS Code repository using the GitHub REST API.

The script fetches issue data, calculates metrics, applies business rules, and sends Slack notifications.

## Features

- Fetches GitHub issues using Requests
- Calculates:
  - Total open issues
  - Issues created in the last 24 hours
  - Bug issues
  - High-priority issues
  - Top 5 recent issues
- Sends formatted Slack notifications
- Uses environment variables for configuration
- Retry mechanism for API failures
- Error logging
- CSV export

## Repository Monitored

microsoft/vscode

## Setup

### Clone Project

```bash
git clone <repository_url>
cd github_issue_monitor
```

### Create Virtual Environment

```bash
python -m venv venv
```

### Activate Virtual Environment

Windows:

```bash
venv\Scripts\activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Configure Environment Variables

Create a `.env` file:

```env
SLACK_WEBHOOK_URL=YOUR_WEBHOOK_URL
REPO_OWNER=microsoft
REPO_NAME=vscode
```

### Run

```bash
python main.py
```

## Output

### Slack Notification

The script sends a formatted Slack message containing:

- Open issues
- New issues (24h)
- Bug issues
- High-priority issues
- Top 5 recent issues

### CSV Report

The script generates:

```text
issues_report.csv
```

### Logs

The script generates:

```text
monitor.log
```

## Business Rules

An alert is triggered when:

- High-priority issues >= 3

OR

- New bug issues in the last 24 hours >= 10