from __future__ import annotations

from .schema import MeetingNotes


def markdown(n: MeetingNotes) -> str:
    out = [f"# {n.title}", "", n.summary, ""]
    if n.decisions:
        out += ["## Decisions", *[f"- {d}" for d in n.decisions], ""]
    out += ["## Action items", "", "| Owner | Task | Due | Priority |", "|---|---|---|---|"]
    for a in sorted(n.action_items, key=lambda a: (a.due is None, a.due, a.owner)):
        flag = " (client waiting)" if a.client_facing else ""
        out.append(f"| {a.owner} | {a.title}{flag} | {a.due or '-'} | {a.priority} |")
    out.append("")
    if n.open_questions:
        out += ["## Open questions", *[f"- {q}" for q in n.open_questions], ""]
    if n.risks:
        out += ["## Risks", *[f"- {r}" for r in n.risks], ""]
    out += ["## Recap email", "", n.recap_email, ""]
    return "\n".join(out)
