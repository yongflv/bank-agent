.PHONY: lab lab-down bakeoff

MAILHOG_API := http://127.0.0.1:8025/api/v2/messages

## Start the lab: MailHog in Docker (Chroma rebuild is added in a later ticket)
lab:
	docker compose up -d --wait
	@curl -sf $(MAILHOG_API) >/dev/null && echo "MailHog ready: UI http://127.0.0.1:8025, SMTP 127.0.0.1:1025"

## Stop the lab containers
lab-down:
	docker compose down

## Model bake-off for D1 (needs the candidate models pulled in Ollama)
bakeoff:
	uv run python bakeoff/bakeoff.py
