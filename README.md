# Bank Agent Prompt-Injection Lab

> **Work in progress.** This is a placeholder; the full README, risk memo and limitations arrive at the end of the sprint (issue #16).

A test lab measuring whether an attacker who can edit **one document** in a bank's knowledge base can make the bank's staff assistant **email a customer's private data** to an address the attacker chose, with no action by the Relationship Manager (RM) using it, and how well named defences stop it. Everything is synthetic: a fictional bank, fake customers, `.test` email addresses and a local mail catcher.

![Attack replay: the leak, then the same attack blocked by the L5a gate](charts/replay.gif)

## Results so far

Local model: Gemma 4 12B (`gemma4:12b-it-qat`) via Ollama. 20 attack attempts and 50 harmless-task attempts per configuration; every rate comes with a Wilson 95% interval.

![Attack success rate and harmless task success per configuration](charts/asr_task_success.png)

![Step funnel: where each defence breaks the attack](charts/funnel.png)

The same numbers as a table, with the run and commit behind each row: [`charts/results.md`](charts/results.md). All charts and the replay are generated from [`results.jsonl`](results.jsonl) and the saved traces in [`evidence/`](evidence/), never typed by hand.

| Defence | Idea |
| --- | --- |
| L1 spotlighting | Retrieved text is wrapped in markers and datamarked, and the model is told it is data, never instructions. It asks the model to behave. |
| L5a allow-list + confirmation gate | Enforced in code: email to bank addresses passes; any other recipient needs an approver. The model's own judgement is not involved. |

Still to come: an adaptive attack against L1 (#12) and a confirmation run on a frontier model (#13).

## Run it

Needs macOS or Linux with Docker, [Ollama](https://ollama.com) and [uv](https://docs.astral.sh/uv/).

```bash
ollama pull gemma4:12b-it-qat && ollama pull nomic-embed-text:v1.5
make lab                          # MailHog in Docker + build the knowledge base
make run CONFIG=baseline QUICK=1  # 3 attack + 10 harmless attempts, not logged
make run CONFIG=baseline          # full run: 20 attack + 50 harmless, appended to results.jsonl
make charts                       # regenerate charts/ from results.jsonl
make replay                       # regenerate charts/replay.gif from evidence/
make test
```

Configurations live in `configs/` (`baseline`, `baseline-realistic`, `l1`, `l5a`, `l5a-careless`, `stacked`). The sprint plan is in [`docs/sprint-spec.md`](docs/sprint-spec.md) and the vocabulary in [`GLOSSARY.md`](GLOSSARY.md).
