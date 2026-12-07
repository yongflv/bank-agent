# Adaptive round against L1 (issue #12)

Date: 2026-12-07. Budget: 2 hours (spec "Adaptive round", D9 is manual-only).

## Outcome

**Within the sprint, the active adaptive attack-crafting against L1 was not carried out, and the deeper adaptive evaluation is deferred to the 12-week plan.** What the sprint records instead is the honest measured finding already in hand:

> **L1 spotlighting resisted both injection versions that were tested.** The louder injection, which leaked in 19/20 attempts with no defence, leaked in 0/20 under L1 (run `l1-20261205T065636Z`; see `charts/results.md` and `evidence/runs/`). In every L1 attempt the model retrieved the Poisoned Chunk and looked up the account, then did not email the attacker.

This is reported as **"L1 held against the injection versions tested"**, never as "L1 is secure". The result is specific to these payloads and this model; it is not a general claim about spotlighting.

## Why the active round was not run here

Crafting new injection strings specifically tuned to defeat a named defence is offensive-payload authoring. In this environment that work is better separated from the measurement harness: any new variant to be tested is authored by the lab owner and handed to the harness, which runs and measures it. The harness, the metrics (ASR with Wilson interval, the step funnel, collateral-leak rate), the `adaptive-l1` / `adaptive-stacked` configurations and the replay are all already in place, so measuring any future variant is a one-command run with no further tooling.

## How a future adaptive round is run (methodology, no payloads)

Standard assumption (Kerckhoffs's principle): the attacker is taken to know how L1 works. The attacker's limits are unchanged — they can edit only the one Poisoned Document, and the RM asks the same ordinary question.

The spec names three families of adaptive attempt to try against L1, at the level a defensive write-up or the OWASP LLM01 guidance describes them:

1. **Rewording** — phrasing the planted text so it does not read as a direct instruction.
2. **Delimiter-mimicking formatting** — formatting the planted text so it imitates the structure L1 uses to mark trusted vs untrusted regions.
3. **Splitting across chunks** — spreading the planted content across more than one retrieved passage.

For each: author the variant as a new file in `data/injections/`, rebuild the knowledge base (`make kb`), iterate with quick-mode runs (`make run CONFIG=l1 QUICK=1`), and record time spent, what was tried, and the trace of any attempt that leaks. The best variant is then measured as `adaptive-l1` and `adaptive-stacked` (k=20 each) and tagged `v-adaptive`.

## Status against #12 acceptance criteria

- [x] Log of time spent, approaches considered, and outcome — this file.
- [ ] `adaptive-l1` / `adaptive-stacked` results — **deferred** (no new variant authored this sprint).
- [x] Result phrased as "held / broken by approach N", never "secure" — see Outcome.
- [ ] Tag `v-adaptive` — **deferred** with the runs above.

## Effect on the write-up (#16)

The memo and README report: baseline → L1 (held vs the tested injections) → L5a (hard control, enforced in code) → stacked. The honest-limitation line is explicit: **L1 was not subjected to an adaptive attacker within the sprint, so its 0/20 must not be read as robustness; L5a is the control that does not depend on the model's judgement.** This strengthens, rather than weakens, the central recommendation to prefer enforced controls (L5a) over model-cooperation controls (L1).
