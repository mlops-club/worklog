# ADR 0003: Attribute Tokens Through parentUuid, One Count per message.id

**Purpose**: Record how token usage in Claude Code transcripts is tied to prompts and intents

**Scope**: `report` and any later cost calculation

**Overview**: Usage lives on assistant lines, which carry no `promptId`. worklog follows each assistant
    line's `parentUuid` back to the user line that has the `promptId`, and counts each API response
    (`message.id`) once, because one response is written as several lines that repeat the same usage

**Dependencies**: `worklog.py` (`report`, `prompt_id_of`), Claude Code transcripts under `~/.claude/projects`

**Exports**: The attribution rule

**Related**: ADR 0001, ADR 0004

---

**Status**: Accepted

## Context

Measured on one real session:

- User lines: 742 of 742 carry `promptId`. Assistant lines: 0 of 1,271 do.
- Following `parentUuid` reached a user line with a `promptId` for 1,273 of 1,273 assistant lines. The
  chain can pass through `attachment` lines, not only user and assistant lines.
- One API response is written as one line per content block (thinking, tool use, text), sharing
  `message.id` and `requestId` with `apiBlockIndex` 0, 1, 2, and each line repeats the same
  `usage`. 1,369 assistant lines held 643 distinct `message.id` values; summing every line overcounted
  one prompt by about 2.4 times.
- Subagent transcripts (`<session>/subagents/*.jsonl`) carry the parent's `promptId` on their user lines:
  1,746 of 1,749 subagent assistant lines resolved. The 3 that did not were fork subagents whose chain
  points to a line missing from the logs.
- Tool results, meta lines, task notifications, interruptions and compaction summaries are also
  `type: "user"`. Current logs mark real prompts with `origin.kind: "human"`.

## Decision

1. A prompt's assistant lines are those whose `parentUuid` chain reaches its user line, in the main
   transcript or a subagent transcript.
2. Each `message.id` is counted once (fallbacks: `requestId`, then `uuid`).
3. Lines whose chain never reaches a prompt are skipped.
4. The Stop hook files a prompt once per session even if Stop fires again for it.

## Alternatives considered

- **Assign assistant lines to the nearest earlier user line by position**: breaks with parallel
  subagents and interleaved tool results.
- **Use Agents View's tables**: they keep `uuid` and `parentUuid` but not `promptId`, so they cannot do
  this alone. See ADR 0004 for using them for prices.

## Verification

Slice 1 tests cover the parentUuid chain, a subagent file and the duplicate-line case. A hand count on one
real prompt matched: 19 assistant lines, 9 API responses, 1,790 output tokens.
