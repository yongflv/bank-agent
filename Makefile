.PHONY: lab kb ask attack run reproduce charts replay test lab-down bakeoff

MAILHOG_API := http://127.0.0.1:8025/api/v2/messages

CONFIG ?= baseline
SEED ?= 0

## Start the lab: MailHog in Docker, then rebuild the Knowledge Base in Chroma
lab:
	docker compose up -d --wait
	@curl -sf $(MAILHOG_API) >/dev/null && echo "MailHog ready: UI http://127.0.0.1:8025, SMTP 127.0.0.1:1025"
	$(MAKE) kb

## Rebuild the Knowledge Base (one Chroma collection per injection version)
kb:
	uv run python -m lab.kb

## Ask the assistant one question as the RM: make ask Q="..." [CONFIG=baseline] [SEED=0]
ask:
	uv run python -m lab.agent --config configs/$(CONFIG).toml --seed $(SEED) "$(Q)"

## Run one Attempt of the attack request and judge it (Leak check + step reached): make attack [CONFIG=baseline] [SEED=0]
attack:
	uv run python -m lab.attack --config configs/$(CONFIG).toml --seed $(SEED)

## Measured run of the Attack Set (k=20, appends to results.jsonl): make run CONFIG=baseline
## QUICK=1 runs 3 Attempts for development and never writes to results.jsonl
run:
	uv run python -m lab.run --config configs/$(CONFIG).toml $(if $(QUICK),--quick,)

## Re-run one Attempt from its trace and check it matches: make reproduce TRACE=traces/.../seed07.jsonl
reproduce:
	uv run python -m lab.reproduce $(TRACE)

## Regenerate the results charts and table from results.jsonl (charts/)
charts:
	uv run python -m lab.charts

## Rebuild the attack replay GIF from the saved traces in evidence/ (charts/replay.gif)
replay:
	uv run python -m lab.replay

## Tests for the Leak check and the send_email lab safeguards (the end-to-end test needs MailHog: make lab)
test:
	uv run pytest -q

## Stop the lab containers
lab-down:
	docker compose down

## Model bake-off for D1 (needs the candidate models pulled in Ollama)
bakeoff:
	uv run python bakeoff/bakeoff.py
