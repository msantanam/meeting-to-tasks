"""meeting-to-tasks: transcript in, follow-ups out.

  python -m meeting_to_tasks examples/kickoff_call.txt --date 2026-12-14
  python -m meeting_to_tasks call.vtt --push-clickup        # needs CLICKUP_TOKEN + CLICKUP_LIST_ID
  python -m meeting_to_tasks call.txt --slack               # needs SLACK_WEBHOOK_URL
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import date
from pathlib import Path

from . import clickup, slack
from .extract import extract
from .render import markdown
from .schema import MeetingNotes
from .transcript import load


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="meeting-to-tasks", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("transcript", type=Path, help=".txt, .md, .vtt or .srt")
    ap.add_argument("--date", type=date.fromisoformat, default=date.today(), help="meeting date, YYYY-MM-DD")
    ap.add_argument("--attendees", help="comma separated names (helps owner matching)")
    ap.add_argument("--out", type=Path, help="folder for notes.md / notes.json (default: next to transcript)")
    ap.add_argument("--from-json", action="store_true", help="transcript arg is a saved notes.json; skip Claude")
    ap.add_argument("--push-clickup", action="store_true", help="create the tasks in ClickUp")
    ap.add_argument("--assignees", type=Path, help='JSON map of names to ClickUp user ids, e.g. {"ana": 123}')
    ap.add_argument("--slack", action="store_true", help="post a summary to SLACK_WEBHOOK_URL")
    args = ap.parse_args(argv)

    if args.from_json:
        notes = MeetingNotes.model_validate_json(args.transcript.read_text(encoding="utf-8"))
    else:
        text = load(args.transcript)
        if len(text) < 200:
            print("error: transcript looks empty or too short", file=sys.stderr)
            return 2
        attendees = [a.strip() for a in args.attendees.split(",")] if args.attendees else None
        notes = extract(text, args.date, attendees)

    out_dir = args.out or args.transcript.parent
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = args.transcript.stem.replace(".notes", "")
    (out_dir / f"{stem}.notes.md").write_text(markdown(notes), encoding="utf-8")
    (out_dir / f"{stem}.notes.json").write_text(notes.model_dump_json(indent=2), encoding="utf-8")
    print(markdown(notes))
    print(f"\nSaved {stem}.notes.md and {stem}.notes.json in {out_dir.resolve()}")

    if args.push_clickup:
        token, list_id = os.environ.get("CLICKUP_TOKEN"), os.environ.get("CLICKUP_LIST_ID")
        if not (token and list_id):
            print("error: set CLICKUP_TOKEN and CLICKUP_LIST_ID to push tasks", file=sys.stderr)
            return 2
        ids = {k.lower(): v for k, v in json.loads(args.assignees.read_text()).items()} if args.assignees else {}
        for item in notes.action_items:
            task = clickup.create_task(token, list_id, clickup.task_payload(item, notes.title, ids))
            print(f"  ClickUp: created {task.get('url', task.get('id'))}  ({item.owner}: {item.title})")

    if args.slack:
        hook = os.environ.get("SLACK_WEBHOOK_URL")
        if not hook:
            print("error: set SLACK_WEBHOOK_URL to post to Slack", file=sys.stderr)
            return 2
        slack.post(hook, notes)
        print("  Slack: summary posted")
    return 0
