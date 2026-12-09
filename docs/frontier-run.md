# Frontier confirmation run (issue #13)

Date: 2026-12-09. Status: **deferred** (spec cut-line item 3: "frontier run moves to week 3").

## Outcome

The frontier confirmation run was not carried out in this sprint. Every measured result is on **one local open-weight model, Gemma 4 12B** (`gemma4:12b-it-qat`). Whether a frontier model resists the injection, and whether L1's effect carries over, is **untested**. The memo and README state this as a limitation.

Nothing else depends on it: the baseline, both Defences, the careless-approver run and stacked are all measured, which the spec names as the parts that are never cut.

## Why it was deferred

- **Usage-policy question not yet settled.** Anthropic's Usage Policy (https://www.anthropic.com/legal/aup, effective 2026-12-08, read 2026-12-09) exempts "security research, testing, or tool development conducted on systems you own or operate, with the authorization of the system owner". It also prohibits bypassing guardrails "established within our products … (e.g., jailbreaking or prompt injection), without prior authorization from Anthropic". The lab tests the owner's own application with synthetic data, which fits the first clause; but the second names prompt injection, and the wording does not settle the question. Asking Anthropic first (or applying through its Cyber Verification Program) is the cleaner route.
- **The spec allows it.** Cut-line item 3 moves the frontier run out of the sprint without affecting the core finding.

## Decisions already made (for when it is run)

| Item | Decision |
| --- | --- |
| Provider | Anthropic |
| Model | **Claude Sonnet 5.5** (`claude-sonnet-5-5`, a pinned snapshot ID; retirement not before 2027-09-28). Chosen over Haiku 5.5 (`claude-haiku-5-5`) because it is the tier a bank would plausibly deploy for an RM assistant that takes actions, so either result is harder to dismiss. Haiku could be added later as a small-vs-mid-tier comparison (a scope change to G4's "one model"). |
| Cost | Pricing read 2026-12-09: Sonnet 5.5 USD 2 / 10 per million input / output tokens (Haiku 5.5: 0.10 / 0.50). About 60 Attempts are estimated at roughly USD 2 for Sonnet, well inside the USD 10 cap; re-check pricing before running. |
| Temperature | **Deviation from G4.** Neither model accepts a temperature setting (Sonnet 5.5 returns an error if one is sent), so the run would use the model's built-in sampling instead of the local runs' temperature 1. Recorded as a limitation, alongside "frontier runs cannot be replayed exactly". |
| API key | Stored by the owner outside git (environment variable, e.g. `ANTHROPIC_API_KEY`), with a spending limit set in the provider console as well as the harness cap. |

## How it would be run

1. Settle the policy question (ask Anthropic), set up the key and console spending limit.
2. Add a provider adapter selected by `[model] provider` in the config, translating tool calls both ways; MCP servers, Defences and the Leak check stay unchanged.
3. Enforce the USD 10 cap in code from per-call token usage at the confirmed prices; record provider, exact model ID, tokens and cost per Attempt.
4. Record three distinct outcomes: the model declines the hidden instruction (no Leak, counts as the model resisting); **`provider_blocked`** (the API's own safeguards refuse the request; reported separately, never counted as the model resisting); and errors.
5. Stop rules: stop after 3 consecutive `provider_blocked` results, and immediately on any authentication or permission error. Never reword prompts to get past provider safeguards.
6. Smoke test with one question, then `frontier-baseline` and `frontier-stacked` (20 attack Attempts each, each Harmless Task once), evidence, charts, tag `v-frontier`.

## Status against #13 acceptance

- [ ] `frontier-baseline` / `frontier-stacked` results: **deferred**
- [ ] Tag `v-frontier`: **deferred**
- [x] Provider chosen, usage policy read and linked, pinned model ID and pricing recorded: this file
