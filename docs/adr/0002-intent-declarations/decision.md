# ADR 0002: Claude Declares Intents in Its Reply

**Purpose**: Record how worklog learns what goal a prompt serves, why, and who asked

**Scope**: The `remind` and `stop` hooks and the declaration lines Claude writes

**Overview**: Before each reply, a UserPromptSubmit hook tells Claude the session's current intent and
    asks it to end any reply that opens a new intent with `Intent:`, `Why:` and, if someone else asked,
    `Requester:` lines. The Stop hook reads those lines from Claude's final text. No extra model call

**Dependencies**: `worklog.py` (`remind`, `stop`, `parse`), `settings.yaml` (`default_requester`)

**Exports**: The declaration line format

**Related**: ADR 0001, `docs/slice-1/intent-slice.html`

---

**Status**: Accepted

## Context

- An intent is a goal the user is pursuing. It usually spans many prompts (one real goal took 28).
- Of 128 sampled turns, 122 served a single intent, so one active intent per session at a time fits.
- Who asked and why are judgements. Only the conversation can supply them.

## Decision

1. `remind` injects: the current intent (or none yet), and the instruction to write a declaration when a
   prompt opens a new intent.
2. A declaration is the last `Intent: <text>`, `Why: <text>` and `Requester: <name>` lines in Claude's
   final text after the prompt.
3. `why` defaults to `unknown`. `requester` defaults to `default_requester` from `settings.yaml`, and
   `requester_source` records `stated` or `assumed`.
4. A prompt with no declaration is filed under the session's current intent.

## Alternatives considered

- **A separate classifier call (for example Haiku) on every prompt**: extra cost and latency, and it sees
  less context than the Claude doing the work. Kept as a possible fallback for a session's first prompt.
- **The user tags intents by hand**: reliable but nobody keeps it up.

## Consequences

- Title, why and requester are Claude's inferences, so they can be wrong. A day review can correct them
  by appending events (ADR 0001).
- Multi-intent prompts (about 5%) are filed under one intent; splitting them is future work.

## Verification

End-to-end run with real hooks in a throwaway headless session: Claude wrote the declarations without
being asked beyond the hook text. "Seth asked me to..." became requester Seth, stated; a follow-up filed
under the same intent; "different task" opened a new one.
