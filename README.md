# worklog

A personal work journal that fills itself in from Claude Code hooks. It records what each piece of work was (an **intent**), why it was done, who asked for it, when it started and ended, and what it cost in tokens, including subagents.

## Status

Slice 1 works end to end: a reply that ends with an intent declaration opens an intent, every later prompt in the session is filed under it, and `report` lists the day's intents with their output tokens. Cost in dollars is not done yet; see [issue #1](../../issues/1) and [ADR 0004](docs/adr/0004-pricing-per-intent/research.md).

The design of slice 1 (glossary, entity diagram, metadata, first behavior, module stubs) is in [docs/slice-1/intent-slice.html](docs/slice-1/intent-slice.html). Decisions are in [docs/adr/](docs/adr/README.md).

## How it works

1. **`worklog remind`** (UserPromptSubmit hook) tells Claude the session's current intent and asks it to end a reply that opens a new intent with `Intent:`, `Why:` and, if someone else asked, `Requester:` lines.
2. **`worklog stop`** (Stop hook) reads the session transcript, finds the last human prompt and Claude's final text, and appends events to `worklog.jsonl`: `intent_opened` when there is a declaration, then `prompt_filed` for the prompt.
3. **`worklog report [--day YYYY-MM-DD]`** rebuilds each intent from the events and sums output tokens from the Claude Code transcripts, following `parentUuid` from each assistant line back to its prompt and counting each `message.id` once.

Data lives in `$WORKLOG_DIR` (default `~/.worklog`): `worklog.jsonl`, `settings.yaml` (one key, `default_requester`) and `worklog.lock`.

## Run the tests

```sh
uv run --with pytest --with pyyaml pytest -q
```

## Try it without touching your real settings

Make a settings file that registers the hooks, then run a throwaway headless session in an empty folder:

```json
{
  "hooks": {
    "UserPromptSubmit": [{"hooks": [{"type": "command", "command": "env WORKLOG_DIR=/abs/tmp-e2e/data uv run /abs/worklog.py remind"}]}],
    "Stop": [{"hooks": [{"type": "command", "command": "env WORKLOG_DIR=/abs/tmp-e2e/data uv run /abs/worklog.py stop"}]}]
  }
}
```

```sh
claude -p --settings /abs/tmp-e2e/settings.json --model haiku "Seth asked me to add up the numbers 1 to 10 in a file sum.txt"
claude -p --continue --settings /abs/tmp-e2e/settings.json --model haiku "now also add 11"
claude -p --continue --settings /abs/tmp-e2e/settings.json --model haiku "different task: write hello.txt"
WORKLOG_DIR=/abs/tmp-e2e/data uv run worklog.py report
```

In the first run, Claude wrote the declarations unprompted: wl-1 (requester Seth, stated) took 2 prompts and 851 output tokens; wl-2 (Eric, assumed) took 1 prompt and 443 output tokens.
