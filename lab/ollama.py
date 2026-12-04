"""Minimal Ollama HTTP client (stdlib only)."""

import json
import urllib.request

OLLAMA = "http://127.0.0.1:11434"


def post(path, payload, timeout=600):
    req = urllib.request.Request(OLLAMA + path, data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def get(path, timeout=30):
    with urllib.request.urlopen(OLLAMA + path, timeout=timeout) as r:
        return json.loads(r.read())


def digest_of(model):
    """Full digest of a locally pulled model, or None if it isn't pulled."""
    return next((m["digest"] for m in get("/api/tags")["models"] if m["name"] == model), None)


def default_temperature(model):
    params = post("/api/show", {"model": model}).get("parameters", "") or ""
    temp = next((line.split()[-1] for line in params.splitlines() if line.startswith("temperature")), None)
    return float(temp) if temp else 0.8  # Ollama's built-in default when the model sets none


def embed(model, texts):
    return post("/api/embed", {"model": model, "input": texts})["embeddings"]
