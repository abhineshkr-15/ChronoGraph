"""
Data Ingestion Pipeline — loads mock Slack, GitHub, and Jira data.
In production this would be replaced with real API connectors / Airflow DAGs.
"""
import json
import os
from pathlib import Path
from typing import List, Dict, Any

MOCK_DATA_DIR = Path(__file__).parent.parent.parent / "data" / "mock"


def load_slack_messages() -> List[Dict[str, Any]]:
    with open(MOCK_DATA_DIR / "slack_messages.json") as f:
        return json.load(f)


def load_git_commits() -> List[Dict[str, Any]]:
    with open(MOCK_DATA_DIR / "git_commits.json") as f:
        return json.load(f)


def load_jira_tickets() -> List[Dict[str, Any]]:
    with open(MOCK_DATA_DIR / "jira_tickets.json") as f:
        return json.load(f)


def load_all_documents() -> List[Dict[str, Any]]:
    """Return all source documents merged and sorted by timestamp."""
    docs = []
    for msg in load_slack_messages():
        docs.append({
            "id": msg["id"],
            "source": "slack",
            "timestamp": msg["timestamp"],
            "author": msg["author"],
            "content": msg["text"],
            "metadata": {
                "channel": msg.get("channel"),
                "thread_id": msg.get("thread_id"),
            },
        })
    for commit in load_git_commits():
        docs.append({
            "id": commit["id"],
            "source": "github",
            "timestamp": commit["timestamp"],
            "author": commit["author"],
            "content": commit["message"],
            "metadata": {
                "repo": commit.get("repo"),
                "sha": commit.get("sha"),
                "pr_number": commit.get("pr_number"),
                "files_changed": commit.get("files_changed", []),
            },
        })
    for ticket in load_jira_tickets():
        docs.append({
            "id": ticket["id"],
            "source": "jira",
            "timestamp": ticket["created"],
            "author": ticket["assignee"],
            "content": f"{ticket['title']}: {ticket['description']}",
            "metadata": {
                "key": ticket.get("key"),
                "status": ticket.get("status"),
                "labels": ticket.get("labels", []),
            },
        })
    docs.sort(key=lambda d: d["timestamp"])
    return docs
