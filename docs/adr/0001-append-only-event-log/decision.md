# ADR 0001: Append-Only JSONL Event Log

**Purpose**: Record where worklog keeps its data and why it never edits a line

**Scope**: The intent and prompt records written by the Stop hook

**Overview**: Hooks append one JSON line per event to `worklog.jsonl`. Two kinds exist:
    `intent_opened` and `prompt_filed`. Nothing is edited after it is written. Values that would need
    an edit, such as an intent's end time or a session's current intent, are derived when the log is read

**Dependencies**: `worklog.py` (`append`, `open_intent`, `current_intent`, `intents`, `prompts`)

**Exports**: The event schemas below

**Related**: ADR 0002, ADR 0003, `docs/slice-1/intent-slice.html`

---

**Status**: Accepted

## Context

- Several Claude Code sessions and their subagents run at once, and each runs the Stop hook when it
  finishes a reply. Two hooks can write at the same moment.
- An earlier draft used a `current` table with one row per session and an `intents` table whose `end`
  column was updated later. Both need edits, and an edit from one session can overwrite another's.
- DuckDB allows one writing process per file and errors rather than waits, so a rare collision drops a
  write. SQLite in WAL mode waits, which is safer, but still means edits.
- The person reading the data wanted it readable as JSON.

## Decision

1. Hooks append to `$WORKLOG_DIR/worklog.jsonl`. Lines are never edited or deleted.
2. `intent_opened`: `id`, `intent`, `why`, `requester`, `requester_source`, `session_id`, `prompt_id`, `at`.
3. `prompt_filed`: `prompt_id`, `session_id`, `intent_id`, `at`.
4. `at` is the prompt's ISO UTC timestamp copied from the Claude Code transcript; `report` shows local time.
5. Derived, never written: an intent's `end` (the `at` of the next `intent_opened` in the same session),
   and a session's current intent (the `intent_id` of its last `prompt_filed`).
6. Ids are `wl-N`, the highest existing number plus one, minted under an `fcntl` lock on `worklog.lock`.

## Alternatives considered

- **Normalized tables with an updated `end` column and a `current` table**: needs edits from many writers.
- **One nested JSON document per intent**: readable, but every prompt rewrites the document, so parallel
  sessions can overwrite each other, and queries by session or day get harder.
- **DuckDB file written by the hooks**: single writer, errors on collision. DuckDB stays a good reader.

## Consequences

- Readers rebuild state from the whole log. Fine at the expected size; revisit if the log grows large.
- A prompt filed under the wrong intent is fixed by appending a correcting event later, not by editing.

## Verification

Slice 1 tests: the first-behavior scenario checks the two new lines and that earlier lines are unchanged;
8 concurrent processes opening intents get distinct ids.
