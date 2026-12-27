"""Create ClickUp tasks from action items (ClickUp API v2, standard library only)."""
from __future__ import annotations

import json
import urllib.request
from datetime import datetime, time

from .schema import ActionItem

API = "https://api.clickup.com/api/v2"
PRIORITY = {"urgent": 1, "high": 2, "normal": 3, "low": 4}


def task_payload(item: ActionItem, meeting_title: str, assignee_ids: dict[str, int]) -> dict:
    body = {
        "name": item.title,
        "description": (
            f"{item.context}\n\nOwner: {item.owner}\nFrom meeting: {meeting_title}\n"
            f"Evidence: \"{item.quote}\""
        ),
        "priority": PRIORITY[item.priority],
        "tags": ["from-meeting"] + (["client-waiting"] if item.client_facing else []),
    }
    if item.due:
        # 5pm local on the due day; ClickUp wants Unix milliseconds.
        body["due_date"] = int(datetime.combine(item.due, time(17, 0)).timestamp() * 1000)
        body["due_date_time"] = False
    uid = assignee_ids.get(item.owner.lower())
    if uid:
        body["assignees"] = [uid]
    return body


def create_task(token: str, list_id: str, payload: dict, opener=urllib.request.urlopen) -> dict:
    req = urllib.request.Request(
        f"{API}/list/{list_id}/task",
        data=json.dumps(payload).encode(),
        headers={"Authorization": token, "Content-Type": "application/json"},
        method="POST",
    )
    with opener(req, timeout=30) as resp:
        return json.loads(resp.read().decode())
