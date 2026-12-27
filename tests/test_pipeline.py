import json
from datetime import date
from pathlib import Path
from types import SimpleNamespace

from meeting_to_tasks import cli, clickup, slack
from meeting_to_tasks.extract import extract
from meeting_to_tasks.render import markdown
from meeting_to_tasks.schema import MeetingNotes
from meeting_to_tasks.transcript import captions_to_text

EX = Path(__file__).parent.parent / "examples"
NOTES = MeetingNotes.model_validate_json((EX / "kickoff_call.notes.json").read_text())


class FakeMessages:
    def __init__(self):
        self.kwargs = None

    def parse(self, **kwargs):
        self.kwargs = kwargs
        return SimpleNamespace(parsed_output=NOTES, stop_reason="end_turn")


def test_extract_sends_date_and_transcript_and_uses_schema():
    fake = SimpleNamespace(messages=FakeMessages())
    notes = extract("Ana: I'll send it Friday.", date(2026, 12, 14), ["Ana"], client=fake, model="m")
    sent = fake.messages.kwargs
    assert sent["output_format"] is MeetingNotes
    assert "2026-12-14 (Monday)" in sent["messages"][0]["content"]
    assert "<transcript>" in sent["messages"][0]["content"]
    assert notes.title.startswith("Kora Tea")


def test_vtt_is_cleaned_and_speakers_merged():
    vtt = "WEBVTT\n\n1\n00:00:01.000 --> 00:00:03.000\n<v Ana>Hello there\n\n2\n00:00:03.000 --> 00:00:05.000\n<v Ana>second line\n\n3\n00:00:05.000 --> 00:00:07.000\n<v Ben>Hi\n"
    assert captions_to_text(vtt) == "Ana: Hello there second line\nBen: Hi"


def test_clickup_payload_maps_priority_due_and_assignee():
    item = NOTES.action_items[0]
    p = clickup.task_payload(item, NOTES.title, {"lucia": 42})
    assert p["priority"] == 2 and p["assignees"] == [42]
    assert "client-waiting" in p["tags"]
    assert isinstance(p["due_date"], int)
    undated = next(a for a in NOTES.action_items if a.due is None)
    assert "due_date" not in clickup.task_payload(undated, NOTES.title, {})


def test_clickup_request_shape():
    seen = {}

    class Resp:
        def __enter__(self): return self
        def __exit__(self, *a): pass
        def read(self): return b'{"id": "abc", "url": "https://app.clickup.com/t/abc"}'

    def opener(req, timeout):
        seen["url"], seen["auth"], seen["body"] = req.full_url, req.headers["Authorization"], json.loads(req.data)
        return Resp()

    out = clickup.create_task("tok", "900", {"name": "x"}, opener=opener)
    assert out["id"] == "abc" and seen["url"].endswith("/list/900/task") and seen["auth"] == "tok"


def test_markdown_and_slack():
    md = markdown(NOTES)
    assert "| Lucia | Send media plan" in md and "## Recap email" in md
    assert "*Lucia*" in slack.message(NOTES)["text"]


def test_cli_from_json_writes_files(tmp_path):
    src = tmp_path / "call.notes.json"
    src.write_text(NOTES.model_dump_json())
    assert cli.main([str(src), "--from-json", "--out", str(tmp_path)]) == 0
    assert (tmp_path / "call.notes.md").exists()
