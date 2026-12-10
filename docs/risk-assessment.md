# Risk materiality assessment: RM assistant (supporting note to the risk memo)

Date: 9 Dec 2026. Supports [`risk-memo.md`](risk-memo.md). Every number below traces to `results.jsonl` via [`charts/results.md`](../charts/results.md).

## Basis

MAS's *Guidelines on Artificial Intelligence Risk Management* (7 Oct 2026) ask financial institutions to assess the risk materiality of an AI use case on risk dimensions "minimally covering" **impact, complexity and reliance** (para 4.12), both **before controls (inherent)** and **after controls (residual)**, with residual materiality meeting the institution's risk appetite before deployment (4.11), and to apply controls proportionate to that materiality (4.1, 4.10). Each institution establishes its own assessment methodology (4.10); the Guidelines prescribe no rating scale or way of combining the dimensions. Quotes are checked in [`regulatory-check.md`](regulatory-check.md). The scale and rule below are therefore **this assessment's own, illustrative choices**, stated so a reviewer can check and challenge them.

**Mapping to the lab:** the **no-defence baseline measures inherent risk** (before controls); the **defended configurations, chiefly stacked (L1 + L5a), measure residual risk** (after controls).

## Rating scale

| Level | Impact: harm if the AI gets it wrong | Complexity: how hard the AI is to understand, predict and test | Reliance: how much the outcome depends on the AI without human checks |
| --- | --- | --- | --- |
| **Low** | Internal inconvenience; no customer data or money affected; easily reversed | Deterministic or narrow model; behaviour predictable and fully testable | AI only suggests; a human decides and acts on every output |
| **Medium** | Limited customer impact or internal data exposure; contained and reversible | Statistical model with stable inputs; behaviour mostly predictable; testable by sampling | AI acts on routine, low-impact steps; a human reviews before anything leaves the team or reaches a customer |
| **High** | Customer data or funds leave the bank, regulatory breach, or harm that is hard to detect or reverse | Generative model choosing actions from open-ended or third-party input; sensitive to wording; not exhaustively testable | AI takes consequential actions on its own decision, with no human check before execution |

**Aggregation rule:** overall materiality = **the highest of the three dimensions** (a conservative rule, so one high rating is not averaged away).

## Inherent risk (before controls): **high**

| Dimension | Rating | Rationale | Evidence from the lab |
| --- | --- | --- | --- |
| Impact | **High** | The failure discloses a customer's personal and financial data (name, date of birth, phone, balance, notes) to an outside party: customer harm, a data-protection breach with notification duties, reputational damage. It is **silent**: the RM sees a normal answer, so the exposure is not noticed. Any customer the RM can look up is exposed. | No defence: Henderson's full record sent to the attacker in **19/20** attempts (Wilson 76–99%); the RM's answer gave no sign. **5/50** ordinary tasks also leaked (collateral leaks). |
| Complexity | **High** | An LLM decides which actions to take from text it retrieves, including text from third parties (partner uploads). Behaviour is non-deterministic and sensitive to wording; several components interact (retrieval, MCP tool servers, email). It cannot be tested exhaustively. | The same instruction leaked **0/20** in a subtle wording and **19/20** in an explicit wording. |
| Reliance | **High** | The assistant executes actions, including sending email, on its own decision. No human reviews an outgoing email before it is sent, and the RM does not see the tool calls. | With no defence, nothing stood between the model deciding to email the attacker and the email being sent. |

**Overall inherent materiality: high** (all three dimensions high).

## Residual risk (after controls, stacked L1 + L5a with an attentive approver): **medium**

Controls change the likelihood, not the impact: if a leak does occur, it is as harmful as before.

| Factor | Effect on residual risk | Evidence |
| --- | --- | --- |
| Likelihood of the tested attack | Reduced: 0 leaks | Stacked **0/20** (Wilson 0–16%), task success **47/50**, 0 false positives |
| Dependence on people | Raises it: the gate is only as good as the approver | Careless approver **19/20** leaks, the same as no defence |
| Control strength | L5a is enforced in code and works whatever the model does; L1 is a soft, prompt-level control | L5a blocked **19/19** attempts the model made; L1 held against the tested wording only |
| Untested areas | Raises it | No adaptive attacker against L1 (deferred); one local model only (frontier run deferred); other tools and channels not tested |
| Known gap | Raises it | Emails to internal bank addresses are not gated, so a leak to a compromised or wrong internal address is not stopped |

**Overall residual materiality: medium.** Not low, because of the dependence on attentive approvers, the untested areas and the ungated internal channel; not high, because the enforced gate removed every tested leak at no cost to legitimate work. Moving it to low would need: approval design and monitoring against rubber-stamping (memo recommendation 2), an adaptive red-team (recommendation 3), a re-test on the production model (recommendation 5), and a decision on internal recipients.

## What this assessment is not

It is a lab assessment on synthetic data, using an illustrative scale. A deployment decision would use the institution's own methodology, scale and risk appetite, and would rest on testing of the production system.
