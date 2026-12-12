# Architecture Decision Records

**Purpose**: Index the architecture decision records (ADRs) for worklog

**Scope**: One folder per decision under `docs/adr/`, numbered in order

**Overview**: Each ADR folder holds the research that led to a decision (`research.md`), POC notes
    (`<tool>-poc.md`), the decision record itself (`decision.md`) once it is made, and any supporting
    images. Research is written first; proofs of concept follow; the decision record cites both. A small
    decision can keep its alternatives inside `decision.md` and skip the separate research file

**Related**: `docs/slice-1/intent-slice.html`, `README.md`

---

| ADR | Topic | Research | POC | Decision |
|---|---|---|---|---|
| [0001](0001-append-only-event-log/) | Store worklog data as an append-only JSONL event log | In decision (Alternatives considered) | Slice 1 tests | [decision.md](0001-append-only-event-log/decision.md) (Accepted) |
| [0002](0002-intent-declarations/) | Claude declares intents with `Intent:` / `Why:` / `Requester:` lines | In decision (Alternatives considered) | Slice 1 end-to-end run | [decision.md](0002-intent-declarations/decision.md) (Accepted) |
| [0003](0003-token-attribution/) | Attribute tokens to prompts through `parentUuid`, counting each `message.id` once | In decision (Alternatives considered) | Slice 1 tests | [decision.md](0003-token-attribution/decision.md) (Accepted) |
| [0004](0004-pricing-per-intent/) | Price each API call, then sum per intent | [research.md](0004-pricing-per-intent/research.md) | None yet | Open (issue #1) |
