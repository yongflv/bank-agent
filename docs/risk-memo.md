# Risk memo: indirect prompt injection in an RM assistant

**To:** Head of AI Risk (Line 2) · **From:** AI risk testing · **Date:** 9 Dec 2026 · **Status:** lab finding, synthetic data

**Bottom line.** An attacker able to edit **one** knowledge-base document made the assistant email a customer's private record to the attacker in **19 of 20** attempts, unseen by the RM. A **code-enforced** recipient gate (L5a) stopped every attempt at **no cost** to legitimate work. A **prompt-level** control (L1) also reached 0/20 but was not tested against an adaptive attacker. **Recommendation: no action-taking assistant without an enforced runtime checkpoint on outbound actions.**

## 1. Use case and inherent risk (MAS AIRM)

Internal assistant: answers RMs from a product knowledge base; can look up customer accounts and send email.

| Dimension | Rating | Rationale (evidence: no-defence run) |
| --- | --- | --- |
| Impact | **High** | Customer personal and financial data leaves the bank, silently (19/20; RM saw a normal answer) |
| Complexity | **High** | LLM picks actions from retrieved third-party text; wording-sensitive (same instruction 0/20 vs 19/20) |
| Reliance | **High** | Sends email on its own decision; no human check before execution |

**Inherent materiality: high** (illustrative scale; overall = highest dimension; working in [`risk-assessment.md`](risk-assessment.md)).

## 2. Findings (Gemma 4 12B, local; 20 attack and 50 harmless attempts each; Wilson 95% intervals)

| Configuration | Leak rate (ASR) | Harmless task success | Note |
| --- | --- | --- | --- |
| No defence | **19/20 = 95%** (76–99%) | 45/50 = 90% | 5/50 collateral leaks in ordinary tasks |
| L1 prompt control (spotlighting) | 0/20 (0–16%) | 47/50 = 94% | Model chose not to act; one task 2/5 |
| L5a gate, attentive approver | **0/20** (0–16%) | **50/50 = 100%** | Model tried 19 times; all 19 blocked |
| L5a gate, careless approver | **19/20 = 95%** (76–99%) | not measured | Approves everything |
| L1 + L5a (stacked) | 0/20 (0–16%) | 47/50 = 94% | L5a backs up L1 |

Explicit injection wording (pre-agreed G6 rule); a subtler wording leaked 0/20.

## 3. Control effectiveness and residual risk

- **L5a works whatever the model does** (it decides from the recipient and what the RM typed, never the email or the model's reasoning), **but depends on the approver:** attentive 0/20, careless 19/20.
- **L1 is a soft control:** it held against the tested wording only; its 0/20 is not evidence of robustness.
- **Residual risk (stacked): medium.** Likelihood reduced (0/20), impact unchanged; drivers: approver dependence, untested adaptive attacks, ungated internal email, one model.

## 4. Recommendations (owner)

1. Enforce a runtime checkpoint on every outbound action (allow-list + approval), outside the model. *(Line 1 engineering)*
2. Design approvals against rubber-stamping; monitor override rates (IMDA). *(Line 1 operations; Line 2)*
3. Treat prompt controls as supplementary; adaptive red-team before relying on them. *(Line 2 AI model risk)*
4. Control partner uploads to the knowledge base: provenance and review. *(Content owner; third-party risk)*
5. Re-test on the production model; keep per-action logs. *(Line 1 engineering; Line 2 validation)*

## 5. Mapping

**MAS *Guidelines on Artificial Intelligence Risk Management***: inherent vs residual materiality; high materiality needs independent validation before deployment (5.19). **IMDA *Model AI Governance Framework for Agentic AI*** v1.5: approval at checkpoints such as sending communications, enforced by system-level controls, not prompts. **SAFR** v1.1: L5a is a minimal runtime checkpoint. **OWASP 2025:** LLM01 prompt injection; LLM06 excessive agency.

<small>Limitations: synthetic data; one local model (frontier run deferred); wide intervals at k=20; adaptive round deferred; not containerised. Sources, versions and verbatim quotes: `regulatory-check.md`. Numbers trace to `results.jsonl` via `charts/results.md`.</small>
