from __future__ import annotations

from datetime import date
from typing import Literal, Optional

from pydantic import BaseModel, Field


class ActionItem(BaseModel):
    title: str = Field(description="Starts with a verb, under 80 characters")
    owner: str = Field(description="Person responsible, exactly as named in the meeting; 'Unassigned' if nobody took it")
    due: Optional[date] = Field(description="ISO date if a deadline was said or clearly implied, else null")
    priority: Literal["urgent", "high", "normal", "low"]
    context: str = Field(description="One or two sentences: why it matters and any detail needed to do it")
    client_facing: bool = Field(description="True if the client is waiting on this")
    quote: str = Field(description="Short verbatim snippet from the transcript that supports this item")


class MeetingNotes(BaseModel):
    title: str
    summary: str = Field(description="3 to 5 sentences, plain language")
    decisions: list[str]
    action_items: list[ActionItem]
    open_questions: list[str] = Field(description="Things raised but not resolved")
    risks: list[str] = Field(description="Deadlines, budget or scope risks someone should watch")
    recap_email: str = Field(description="Short, friendly follow-up email to attendees, ready to send")
