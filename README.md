# meeting-to-tasks

**Every client call ends with owned, dated tasks in ClickUp and a recap email ready to send.**

In agencies the work promised on calls leaks: someone forgets to write it down, the owner is unclear, "Friday" means different things to different people. This tool reads a call transcript and produces:

- **Decisions** and a short **summary**
- **Action items** with owner, real due date (relative dates like "Friday" resolved from the meeting date), priority, a "client is waiting" flag, and a **verbatim quote as evidence** so nobody argues about who said what
- **Open questions** and **risks**
- A **recap email** for attendees
- Optional: **ClickUp tasks** created via the API and a **Slack** summary via webhook

It's a cleaner, open version of a workflow I first built with Fireflies, ChatGPT and ClickUp for a marketing agency, where every meeting ended with structured action items already in the project.

## Quick start

```bash
pip install -r requirements.txt
ant auth login            # or set ANTHROPIC_API_KEY
python -m meeting_to_tasks examples/kickoff_call.txt --date 2026-12-14
```

Works with plain text exports (Fireflies, Otter, Fathom, Google Meet), and with `.vtt` / `.srt` caption files from Zoom or Teams.

No API access yet? See the output format without calling Claude:

```bash
python -m meeting_to_tasks examples/kickoff_call.notes.json --from-json
```

## Example

Input: [`examples/kickoff_call.txt`](examples/kickoff_call.txt), a fictional launch kickoff between an agency and a tea brand.
Output format: [`examples/kickoff_call.notes.json`](examples/kickoff_call.notes.json), rendered as:

| Owner | Task | Due | Priority |
|---|---|---|---|
| Sofia | Send updated SOW with launch scope (client waiting) | 2026-12-17 | high |
| Lucia | Send media plan with $15k and $10k scenarios (client waiting) | 2026-12-18 | high |
| Priya | Deliver product photos to Mateo | 2026-12-22 | urgent |
| Mateo | Launch Klaviyo waitlist flow (client waiting) | 2026-12-23 | high |
| Tomas | Share landing page staging link (client waiting) | 2027-01-08 | high |

## Push to ClickUp and Slack

```bash
export CLICKUP_TOKEN=pk_...          # ClickUp > Settings > Apps > API token
export CLICKUP_LIST_ID=900...        # the list's id from its URL
python -m meeting_to_tasks call.vtt --date 2026-12-14 --push-clickup --assignees team.json

export SLACK_WEBHOOK_URL=https://hooks.slack.com/services/...
python -m meeting_to_tasks call.txt --slack
```

`team.json` maps the names people use on calls to ClickUp user ids: `{"Lucia": 4512, "Mateo": 4513}`. Tasks get priority, due date, tags (`from-meeting`, `client-waiting`) and the evidence quote in the description.

## Design notes

- **Structured output, not prompt-and-pray.** Claude fills a Pydantic schema (`schema.py`), so every item has an owner, a valid ISO date or null, and a priority from a fixed set. Bad output fails loudly instead of creating junk tasks.
- **Evidence over trust.** Each task carries the quote it came from. The prompt forbids invented work and guessed dates.
- **Review before push.** The default run only writes `notes.md` / `notes.json`. Creating tasks is an explicit flag, and `--from-json` lets you edit the JSON first and push the corrected version.
- **No heavy dependencies.** ClickUp and Slack calls use the standard library.

## Use it in n8n / Make / Zapier

Run it as a step after your recorder's "transcript ready" trigger (Execute Command node in n8n, or a small webhook wrapper), then route `notes.json` wherever your team works.

## Tests

```bash
pip install pytest && python -m pytest
```

The suite mocks the Claude client, so it runs offline.

MIT License
