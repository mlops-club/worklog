# Handoff: where worklog stands (2026-12-12)

Read this first if you are picking up worklog in a new session.

## Mission

Record, without manual logging, what each piece of work was, why it was done, who asked, and what it cost,
so a person can answer "was it worth it?" and spot ways to improve. The design grew out of a larger
measurement project; this repo is the first working slice.

## Done (slice 1)

- `worklog.py` with `remind`, `stop` and `report`; 10 passing tests in `test_worklog.py`.
- End-to-end run with real hooks in a throwaway headless Claude (`claude -p --settings ...`): Claude wrote
  intent declarations on its own; requester stated vs assumed came out right. See `README.md`.
- Decisions: ADR 0001 (append-only event log), 0002 (intent declarations), 0003 (token attribution).
- Slice design page: `docs/slice-1/intent-slice.html` (glossary, entity diagram, metadata, first behavior,
  module stubs).

## Open

- **Pricing per intent**: issue #1, research in `docs/adr/0004-pricing-per-intent/research.md`. Bookmarked,
  not started.
- The hooks are not installed in the user's real `~/.claude/settings.json`. Ask before installing.
- The slice page's example `at` values show MST strings; the log stores ISO UTC. Update the page.
- Known gaps: the Stop hook may run before the transcript is flushed (untested); `report` lists only
  intents opened that day; prompts filed under `null` (no intent yet) are not shown; multi-intent prompts.
- Glossary nit: "Assistant message" should mean one API response (`message.id`), not one log line.

## Suggested next slice

Pick one with the user. Candidates: install the hooks for real and use it for a day, then review the
report; or start pricing (issue #1).

## Working agreements

- Plain, short copy. No middle dot (·) and no em dashes in docs or UI.
- Ask before changing anything outside this repo, especially `~/.claude/settings.json`.
- Session transcripts are private: read them locally, never send them to external services.
- Specs are written for a newcomer, with no "this" or "here" that depends on context.
