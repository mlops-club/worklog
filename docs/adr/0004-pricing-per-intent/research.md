# ADR 0004 Research: Pricing per Intent

**Purpose**: Collect what is known about turning token usage into dollars per intent, before deciding

**Scope**: Cost per API call, per prompt and per intent, for the main session and its subagents

**Overview**: Slice 1 sums output tokens only, which badly undercounts cost: one real request had 217
    output tokens against about 51,000 tokens of context. Each API call has to be priced on its own,
    from its model, its size band and each token type, and only then summed. Agents View already
    models these rules; whether to reuse it is open

**Related**: Issue #1, ADR 0003

---

**Status**: Research (open)

## What one call's usage looks like

From a real assistant line (`message.usage`): `input_tokens` 2, `cache_creation_input_tokens` 25,186
(all `ephemeral_1h_input_tokens`), `cache_read_input_tokens` 26,054, `output_tokens` 217. Claude Code
writes to the 1-hour cache.

## Rules a correct price has to follow

1. **Per model.** The main session and subagents often run different models, so the rate card comes from
   each call's `model`.
2. **Per token type.** Uncached input, cache writes (5-minute and 1-hour have different rates), cache
   reads and output each have their own rate.
3. **Per request size band.** Some models are tiered on the size of the whole request. Example from the
   pricing table cached 2026-11-03: Claude Haiku 5.5 is $0.10 / $0.50 per million tokens up to 100K and
   $0.50 / $2.50 beyond. Opus 5.5 ($4 / $20, cache reads $0.20) and Sonnet 5.5 ($2 / $10, cache reads
   $0.10) are listed flat. The band is chosen per request, so pricing must happen before summing.
4. **Position in the context does not change a token's price.** What grows over a session is how much
   each request resends, mostly as cheap cache reads; per-call pricing captures that automatically.
5. **Possibly speed.** Fast mode has its own rates. Not yet checked how it shows in transcripts.

Cache-write multipliers for the 1-hour cache are not in the cached table; check the live pricing page.

## Algorithm

```
for each distinct message.id (ADR 0003):
    rates = rate_card(model, request_size = input + cache_write + cache_read, at = timestamp)
    cost  = input * rates.input + cache_write_5m * rates.cw5m + cache_write_1h * rates.cw1h
          + cache_read * rates.read + output * rates.output
    prompt = prompt_id_of(message)              # parentUuid chain
cost(intent) = sum(cost of messages whose prompt is filed under the intent)
```

## Agents View (v0.51.0 source)

- Rates per model include input, output, cache read, a 5-minute cache-write rate and a separate 1-hour
  cache-write rate (`CacheWritePerMTok`, `CacheWrite1hPerMTok`).
- Request bands with `AboveInputTokens`: a request whose input, cache write and cache read tokens sum
  past the threshold prices at that band's rates (`internal/readbase/activityusage.go`).
- A time-stamped price schedule and a usage dedupe key.
- It records `speed`; whether fast mode is priced separately was not confirmed.
- Its `model_pricing` table was empty in a scratch sync. It fills from a pricing refresh that fetches
  LiteLLM or OpenRouter price lists, which was never run.
- It stores message `uuid` and `parentUuid` but not `promptId`, so worklog's prompt-to-intent mapping
  would join onto its messages by uuid.
- Claude Code sometimes writes `type: "cost-state"` lines with a cumulative `totalCostUSD`; Agents View
  stores the last one as the session total. The session examined had none.

## Next steps

1. Run the Agents View pricing refresh on a scratch copy.
2. Compare its rates for Opus 5.5 and Sonnet 5.5 with Anthropic's published prices, including 1-hour cache
   writes.
3. If they match, use its per-message cost or rate schedule and join by uuid; otherwise keep a small rate
   table in worklog that follows the rules above.
4. Check the result by hand on the three prompts from the slice 1 end-to-end run.
