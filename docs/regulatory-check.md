# Regulatory mapping check (supports the risk memo)

Date: 10 Dec 2026. Each claim in [`risk-memo.md`](risk-memo.md) and [`risk-assessment.md`](risk-assessment.md) checked against the primary text. Quotes are verbatim from the PDFs (text extracted with pypdf); "p." is the PDF page number.

Verdicts: **Confirmed** · **Reword** (substance right, wording or citation should change) · **Not found**.

## Sources read

| Short name | Document | Version / date | URL |
| --- | --- | --- | --- |
| AIRM | MAS, *Guidelines on Artificial Intelligence Risk Management* | Final, issued 7 Oct 2026; effective 7 Oct 2027 (s.3-4), 7 Oct 2028 (s.5-6) | [PDF](https://www.mas.gov.sg/-/media/mas-media-library/regulation/guidelines/bd/guidelines-on-artificial-intelligence-risk-management-for-financial-institutions/guidelines-on-artificial-intelligence-risk-management.pdf) |
| IMDA | IMDA, *Model AI Governance Framework for Agentic AI* | Version 1.5, published 20 May 2026 (updated 5 June 2026) | [PDF](https://www.imda.gov.sg/-/media/imda/files/about/emerging-tech-and-research/artificial-intelligence/mgf-for-agentic-ai.pdf) |
| SAFR | *Safeguards for Agentic Finance at Runtime*, white paper (industry-developed under MAS' BuildFin.ai initiative; published by MAS) | v1.0 3 July 2026; **v1.1 9 Oct 2026** ("Clarify scope and implementation approach; Additional case studies") | [page](https://www.mas.gov.sg/publications/monographs-or-information-paper/2026/safeguards-for-agentic-finance-at-runtime), [v1.1 PDF](https://www.mas.gov.sg/-/media/mas-media-library/development/fintech/ai-safr/safr-v1-1.pdf) |
| OWASP | OWASP Top 10 for LLM Applications 2025 | 2025 | [LLM01](https://genai.owasp.org/llmrisk/llm01-prompt-injection/), [LLM06](https://genai.owasp.org/llmrisk/llm06:2025-excessive-agency/) |

## MAS AIRM

| # | Claim in memo / assessment | Verdict | Primary text |
| --- | --- | --- | --- |
| A1 | Title "*Guidelines on AI Risk Management*" | **Reword** | Cover: "Guidelines on Artificial Intelligence Risk Management", dated 7 October 2026. Final, not a consultation. Cite the full title and date. |
| A2 | Assess risk materiality on, at a minimum, impact, complexity and reliance | **Confirmed** | Para 4.12 (p.15): "should consider various risk dimensions relevant to the FI's context, minimally covering: (a) Impact … (b) Complexity … (c) Reliance" |
| A3 | Impact rating rests on customer data leaving the bank | **Confirmed** | 4.12(a) (p.16): "The nature and sensitivity of the data processed by the AI system or model should also be considered." |
| A4 | Complexity rating rests on a generative model, wording-sensitive, hard to test | **Confirmed** | 4.12(b) (p.16): "Arising from the nature of the AI technology used, the novelty of its application, the data it uses, or the explainability of its outputs." |
| A5 | Reliance rating rests on acting on its own decision, no human check | **Confirmed** (close match) | 4.12(c) (p.16): "including the extent of autonomy granted to the AI system or model and the degree of human involvement or oversight in the process it supports." |
| A6 | Inherent (before controls) and residual (after controls) | **Confirmed** | 4.11 (p.15): "both the inherent risk materiality of an AI use case before the appropriate risk management controls are applied, as well as the residual risk materiality after risk management controls are applied." Also: "residual risk materiality … meets the FI's risk appetite before deployment." |
| A7 | Controls proportionate to materiality | **Confirmed** | 4.1 (p.13): "apply controls proportionate to the assessed risk materiality." 4.10 (p.15): "ensuring that controls are applied proportionately to the risks." |
| A8 | Scale and aggregation left to the institution | **Confirmed** (in substance) | 4.10 (p.15): "An FI should establish an assessment methodology to evaluate the risk materiality of an AI use case based on the nature of its business…". No rating scale or aggregation rule is prescribed in the text. |

Not cited yet, but directly relevant:

- **4.13 (p.16):** "A control function should be designated to establish the risk materiality assessment framework, and to arbitrate or approve the risk materiality of an AI use case." This is the Line 2 role the memo is addressed to.
- **5.19 (p.25-26):** "AI use cases assessed as having high risk materiality should undergo formal independent validation before deployment." The memo rates inherent materiality as high.
- **5.9 (p.20):** human oversight "proportionate to the risk materiality"; "take into account automation bias and decision fatigue". Footnote 37: "human in the loop or over the loop". This supports the careless-approver finding.
- **Footnote 11 (p.6):** points FIs to IMDA's agentic framework for agentic AI.

## IMDA agentic AI framework

| # | Claim | Verdict | Primary text |
| --- | --- | --- | --- |
| I1 | "IMDA agentic AI framework" v1.5, May 2026 | **Confirmed** | Cover (p.1): "Version 1.5 \| Published 20 May 2026 (Updated 5 June 2026)" |
| I2 | "bound risks upfront" | **Confirmed** | Dimension 1 (p.3): "Assess and bound the risks upfront". The four dimensions: Assess and bound the risks upfront; Make humans meaningfully accountable; Implement technical controls and processes; Enable end-user responsibility. |
| I3 | "human oversight able to intercept actions" | **Reword** (the source is stronger and more specific) | 2.2.2 (p.29): "Organisations should define significant checkpoints or action boundaries that require human approval, especially before sensitive actions are executed." Listed under irreversible actions: "permanently deleting data, **sending communications**, making payments". |

Not cited yet, but directly relevant:

- **p.14:** "Enforce human approval through system-level controls where possible, vs prompt-layer guardrails, which may be bypassed or "forgotten"". This is the L5a versus L1 finding in IMDA's own words.
- **p.19:** "prefer deterministic rather than non-deterministic limits, and bound by design … rather than relying on prompts to instruct the agent against accessing certain tools, impose access controls".
- **p.30:** "Human override rate … A low rate may signal rubber-stamping behaviours." This supports memo recommendation 2.
- **p.16:** a lower-exposure example is an agent "who can only access an internal knowledge base which is maintained by trusted internal teams". The lab's partner-upload channel breaks that assumption (memo recommendation 4).

## SAFR

| # | Claim | Verdict | Primary text |
| --- | --- | --- | --- |
| S1 | MAS, SAFR, July 2026 | **Reword** | v1.1 dated 9 Oct 2026 supersedes v1.0 (3 July 2026) (p.3). It is an industry white paper: "Developed through collaboration among financial industry members" (p.6). The MAS page says it was "jointly developed by the financial industry under MAS' BuildFin.ai initiative". Contributors are listed in Annex A: Ant International, Circle, HSBC, J.P. Morgan Chase, Manulife, Mastercard, OCBC, Visa. |
| S2 | Non-binding | **Confirmed**; use the source's words | p.6: "It does not constitute regulatory guidance or supervisory expectations, nor does it prescribe or anticipate future directions for such guidance or expectations". |
| S3 | A runtime checkpoint between proposed action and execution | **Confirmed** | p.17: "SAFR sits between the agent and the execution environment, taking the proposed action and evaluating it deterministically against the relevant controls to decide whether it can be executed by the agent, must be escalated for human decision, or must be rejected." Four outcomes (p.13): Deny, Escalate, Auto-Execute, Observe. |
| S4 | It applies to an email-sending assistant (not just payments) | **Confirmed** | p.17: "not all consequential financial outputs involve payment rails. Where the agent produces … customer communication, the relevant downstream environment may instead be … client communication channel." |
| S5 | L5a is a *minimal* SAFR-style checkpoint | **Fair** | L5a auto-executes to bank addresses, escalates others to an approver and blocks on refusal (Auto-Execute / Escalate / Deny). It has no Agent Identity, Controls Repository or tamper-evident Audit Log, so "minimal" is accurate. |

Not cited yet, but directly relevant:

- **p.20:** reviewers "must have clear authority … Escalating to someone without authority creates the appearance of oversight without making it effective." Escalation volume must be one "the institution can meaningfully process". This matches the careless-approver finding.
- **p.18:** the Rate Limits control lists "adversarial prompt injections" as a threat.

## OWASP

| # | Claim | Verdict | Primary text |
| --- | --- | --- | --- |
| O1 | LLM01 prompt injection | **Confirmed** | "LLM01:2025 Prompt Injection". Scenario 4: "An attacker modifies a document in a repository used by a Retrieval-Augmented Generation (RAG) application", which is the lab's attack. |
| O2 | LLM06 excessive agency (unchecked `send_email`) | **Confirmed** | "LLM06:2025 Excessive Agency". Root causes: "excessive functionality; excessive permissions; excessive autonomy." Mitigation: "Implement authorization in downstream systems rather than relying on an LLM to decide if an action is allowed or not." |

OWASP has also published a 2026 LLM list and a Top 10 for Agentic Applications 2026. The memo cites the 2025 list explicitly, so it stays accurate.

## Edits applied (10 Dec 2026)

1. **Memo §5:** full AIRM title; high materiality needs independent validation before deployment (5.19). IMDA: approval at checkpoints such as sending communications, enforced by system-level controls rather than prompts (p.14, p.29). SAFR cited as v1.1.
2. **Memo §4, recommendation 2:** monitor override rates (IMDA p.30).
3. **Memo footer:** points here for sources, versions and quotes. The memo still fits one A4 page.
4. **risk-assessment.md, Basis:** full title and date; quotes "minimally covering" and cites paras 4.1, 4.10, 4.11 and 4.12.

Not added to the memo for space, but supported above: AIRM 4.11 (residual within risk appetite before deployment), AIRM 4.13 (Line 2 approves materiality), SAFR p.20 (reviewer authority).
