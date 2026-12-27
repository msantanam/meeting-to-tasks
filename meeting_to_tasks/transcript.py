"""Read transcripts from plain text, Fireflies/Otter style exports, or WebVTT/SRT captions."""
from __future__ import annotations

import re
from pathlib import Path

_TS = re.compile(r"^\d{1,2}:\d{2}(:\d{2})?([.,]\d{1,3})?\s*-->\s*\d{1,2}:\d{2}")
_CUE_NUM = re.compile(r"^\d+$")


def load(path: Path) -> str:
    text = Path(path).read_text(encoding="utf-8-sig")
    if path.suffix.lower() in {".vtt", ".srt"}:
        return captions_to_text(text)
    return text.strip()


def captions_to_text(text: str) -> str:
    """Drop cue numbers/timestamps and merge consecutive lines from the same speaker."""
    lines: list[str] = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line == "WEBVTT" or _TS.match(line) or _CUE_NUM.match(line):
            continue
        line = re.sub(r"<v\s+([^>]+)>", r"\1: ", line).replace("</v>", "")
        if lines and ":" in line and lines[-1].split(":", 1)[0] == line.split(":", 1)[0]:
            lines[-1] += " " + line.split(":", 1)[1].strip()
        else:
            lines.append(line)
    return "\n".join(lines)
