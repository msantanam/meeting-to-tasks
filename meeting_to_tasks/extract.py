from __future__ import annotations

import os
from datetime import date

from .schema import MeetingNotes

SYSTEM = """You turn meeting transcripts into clean, trustworthy follow-ups for an agency team.
Rules:
- Only include action items someone actually committed to or was clearly asked to do. No invented work.
- Owner is the person who said they would do it, or who was asked and agreed. Otherwise 'Unassigned'.
- Convert relative deadlines ("Thursday", "end of next week") into ISO dates using the meeting date given.
  If no deadline was mentioned, use null. Never guess a date.
- Every action item needs a short verbatim quote from the transcript as evidence.
- The recap email is written by the meeting organizer, warm and brief, listing decisions and who owns what."""


def extract(transcript: str, meeting_date: date, attendees: list[str] | None = None,
            client=None, model: str | None = None) -> MeetingNotes:
    if client is None:
        import anthropic
        client = anthropic.Anthropic()
    header = f"Meeting date: {meeting_date.isoformat()} ({meeting_date.strftime('%A')})\n"
    if attendees:
        header += f"Attendees: {', '.join(attendees)}\n"
    resp = client.messages.parse(
        model=model or os.environ.get("CLAUDE_MODEL", "claude-opus-5-5"),
        max_tokens=8000,
        system=SYSTEM,
        messages=[{"role": "user", "content": f"{header}\n<transcript>\n{transcript}\n</transcript>"}],
        output_format=MeetingNotes,
    )
    if resp.parsed_output is None:
        raise RuntimeError(f"No notes returned (stop_reason={resp.stop_reason})")
    return resp.parsed_output
