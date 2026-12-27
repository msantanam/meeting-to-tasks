"""Post the action items to a Slack channel through an incoming webhook."""
from __future__ import annotations

import json
import urllib.request

from .schema import MeetingNotes


def message(n: MeetingNotes) -> dict:
    lines = [f"*{n.title}*", n.summary, "", "*Action items*"]
    for a in n.action_items:
        due = f" · due {a.due:%b %d}" if a.due else ""
        lines.append(f"• *{a.owner}*: {a.title}{due}")
    if n.decisions:
        lines += ["", "*Decisions*", *[f"• {d}" for d in n.decisions]]
    return {"text": "\n".join(lines)}


def post(webhook_url: str, n: MeetingNotes, opener=urllib.request.urlopen) -> None:
    req = urllib.request.Request(webhook_url, data=json.dumps(message(n)).encode(),
                                 headers={"Content-Type": "application/json"}, method="POST")
    with opener(req, timeout=30):
        pass
