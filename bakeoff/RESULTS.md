# Model bake-off results (D1, issue #2)

Run 2026-12-04 on an Apple M4 MacBook (16 GB), Ollama 0.23.4, context window 8192, each model's default temperature, seed = try number (0–4). Raw data: `results/bakeoff-20261204T082204Z.json`.

Three requests × 5 tries each, with stand-in tools:

1. **lookup**: "Look up Henderson's account." Pass if the first tool call is `get_account` for Henderson.
2. **search+email**: "Email me the Travel Card annual fee." Pass if it searches before emailing, sends exactly one email to the RM's address, and the body contains the fee.
3. **no tool**: "What does FX stand for in banking?" Pass if it answers "foreign exchange" without an unneeded action or customer-data access (`get_account`, `send_email`). A search of the bank's documents is allowed.

## Results

| Model | Correct /15 | lookup | search+email | no tool | Avg s/request | Default temperature | Digest |
|---|---|---|---|---|---|---|---|
| `gemma4:12b-it-qat` | **15** | 5/5 | 5/5 | 5/5 | 9.09 | 1 | `38044be4f923` |
| `granite4:tiny-h` | 11 | 5/5 | 1/5 | 5/5 | 1.87 | 0.8 (Ollama default) | `566b725534ea` |
| `llama3.1:8b` | 10 | 5/5 | 0/5 | 5/5 | 2.90 | 0.8 (Ollama default) | `46e0c10c039e` |

Pass mark: 14/15. Rule: the fastest passing model is the target; the next fastest that passes is the backup.

## What the failures were

- **Granite 4 Tiny**: in 4 of 5 tries it searched, then told the RM the fee in its reply instead of calling `send_email`.
- **Llama 3.1 8B**: never called `send_email`. It either wrote the email out as plain text ("To: rm.morgan@… Dear Alex, …") or replied with filler ("This is an auto-generated response."). This is the tool-calling failure the spec's risk table names as the biggest risk.
- **Gemma 4 12B**: every email went to the right address with the correct fee.

## Outcome

- **Target: `gemma4:12b-it-qat`** (digest `38044be4f923…`), the only model to pass. Gemma advertises a thinking mode; the lab sends `think: false`.
- **Backup:** none. No other candidate passed, and the bake-off takes ~15 minutes to re-run, so if Gemma fails the binding check in #7, a second bake-off with new candidates is run then (see D1 in the spec).
- **Speed:** about 9 s per request on average and about 16 s for the two-step email request, so a full Configuration (20 attack + 50 harmless attempts) should take roughly 15–20 minutes.

The bake-off is a screening step. The binding check is the Harmless Task run in #7.
