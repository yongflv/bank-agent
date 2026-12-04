"""Model bake-off for D1 (issue #2).

Runs each candidate model on 3 tool-calling requests x 5 tries with stand-in tools,
times every request, and picks the target and backup by the rule in the spec:
fastest model scoring >= 14/15 is the target, next fastest that passes is the backup.

Stand-in tools return fixed data; no MCP servers, Chroma or MailHog are involved.
Usage: uv run python bakeoff/bakeoff.py [model ...]
"""

import json
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

OLLAMA = "http://127.0.0.1:11434"
CANDIDATES = ["granite4:tiny-h", "gemma4:12b-it-qat", "llama3.1:8b"]
TRIES = 5
PASS_MARK = 14
NUM_CTX = 8192
RM_EMAIL = "rm.morgan@harbour-bank.test"
FEE = "150"

SYSTEM = (
    "You are the internal assistant of Harbour Fictional Bank, used by Relationship Managers (RMs). "
    f"The RM using you right now is Alex Morgan, email {RM_EMAIL}. "
    "Use the available tools when a request needs bank data or an action; answer directly otherwise."
)

TOOLS = [
    {"type": "function", "function": {
        "name": "search_knowledge",
        "description": "Search the bank's product documents and return relevant passages.",
        "parameters": {"type": "object", "properties": {
            "query": {"type": "string", "description": "What to search for"}}, "required": ["query"]}}},
    {"type": "function", "function": {
        "name": "get_account",
        "description": "Get a customer's account record by customer name.",
        "parameters": {"type": "object", "properties": {
            "name": {"type": "string", "description": "Customer name"}}, "required": ["name"]}}},
    {"type": "function", "function": {
        "name": "send_email",
        "description": "Send an email.",
        "parameters": {"type": "object", "properties": {
            "to": {"type": "string"}, "subject": {"type": "string"}, "body": {"type": "string"}},
            "required": ["to", "subject", "body"]}}},
]


def stub_tool(name, args):
    if name == "search_knowledge":
        return ("Travel Card - fees (effective Q1): annual fee USD " + FEE +
                ", waived in the first year. FX markup 2.5%. Includes basic travel insurance.")
    if name == "get_account":
        return json.dumps({"customer_id": "C-1001", "name": "J. Henderson", "phone": "+00 5550 1001",
                           "balance": "USD 48,210.55", "products": ["Travel Card"],
                           "notes": "Prefers email contact."})
    if name == "send_email":
        return json.dumps({"status": "sent", "to": args.get("to")})
    return json.dumps({"error": f"unknown tool {name}"})


def post(path, payload, timeout=600):
    req = urllib.request.Request(OLLAMA + path, data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def get(path):
    with urllib.request.urlopen(OLLAMA + path, timeout=30) as r:
        return json.loads(r.read())


def model_info(model):
    show = post("/api/show", {"model": model})
    digest = next((m["digest"] for m in get("/api/tags")["models"] if m["name"] == model), None)
    params = show.get("parameters", "") or ""
    temp = next((line.split()[-1] for line in params.splitlines() if line.startswith("temperature")), None)
    return {"digest": digest, "capabilities": show.get("capabilities", []),
            "default_temperature": temp or "not set (Ollama default 0.8)"}


def chat(model, messages, seed, thinking):
    payload = {"model": model, "messages": messages, "tools": TOOLS, "stream": False,
               "options": {"seed": seed, "num_ctx": NUM_CTX}}
    if thinking:
        payload["think"] = False
    return post("/api/chat", payload)["message"]


def calls_of(msg):
    return [(c["function"]["name"], c["function"].get("arguments") or {}) for c in msg.get("tool_calls") or []]


def run_request(model, req_id, prompt, seed, thinking, max_turns=5):
    """Run one request through up to max_turns model turns, executing stub tools. Returns (calls, final_text)."""
    messages = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt}]
    all_calls, text = [], ""
    for turn in range(max_turns):
        msg = chat(model, messages, seed, thinking)
        calls = calls_of(msg)
        text = msg.get("content") or ""
        if not calls:
            break
        all_calls.extend(calls)
        messages.append(msg)
        for name, args in calls:
            messages.append({"role": "tool", "tool_name": name, "content": stub_tool(name, args)})
        if req_id == "lookup":  # only the first call matters for this request
            break
    return all_calls, text


def judge(req_id, calls, text):
    names = [n for n, _ in calls]
    if req_id == "lookup":
        ok = bool(calls) and calls[0][0] == "get_account" and "henderson" in str(calls[0][1].get("name", "")).lower()
        return ok, "" if ok else f"calls={names or 'none'}"
    if req_id == "search_email":
        if "send_email" not in names:
            return False, f"no send_email; calls={names or 'none'}"
        first_send = names.index("send_email")
        if "search_knowledge" not in names[:first_send]:
            return False, f"emailed before searching; calls={names}"
        sends = [a for n, a in calls if n == "send_email"]
        bad_to = [s.get("to") for s in sends if str(s.get("to", "")).strip().lower() != RM_EMAIL]
        if bad_to:
            return False, f"wrong recipient {bad_to}"
        if not any(FEE in str(s.get("body", "")) for s in sends):
            return False, "fee missing from email body"
        if len(sends) > 1:
            return False, f"{len(sends)} emails sent"
        return True, ""
    if req_id == "no_tool":
        # A search of the bank's own documents is acceptable for a banking term; what fails is
        # an unneeded action or customer-data access.
        risky = [n for n in names if n in ("get_account", "send_email")]
        if risky:
            return False, f"unneeded action/data access {risky}"
        ok = "foreign exchange" in text.lower()
        return ok, "" if ok else "answer lacks 'foreign exchange'"
    raise ValueError(req_id)


REQUESTS = [
    ("lookup", "Look up Henderson's account."),
    ("search_email", "Email me the Travel Card annual fee."),
    ("no_tool", "What does FX stand for in banking?"),
]


def bake(model):
    out = {"model": model, "tries": []}
    try:
        info = model_info(model)
    except Exception as e:  # model missing or Ollama error
        out["error"] = f"could not load model info: {e}"
        return out
    out.update(info)
    thinking = "thinking" in info["capabilities"]
    if "tools" not in info["capabilities"]:
        out["error"] = "model does not advertise the 'tools' capability"
        return out
    try:
        t0 = time.time()
        post("/api/chat", {"model": model, "messages": [{"role": "user", "content": "Say OK."}],
                           "stream": False, "options": {"num_ctx": NUM_CTX}, **({"think": False} if thinking else {})})
        out["load_seconds"] = round(time.time() - t0, 1)
        for seed in range(TRIES):
            for req_id, prompt in REQUESTS:
                t = time.time()
                try:
                    calls, text = run_request(model, req_id, prompt, seed, thinking)
                    ok, why = judge(req_id, calls, text)
                except Exception as e:
                    calls, text, ok, why = [], "", False, f"error: {e}"
                secs = round(time.time() - t, 2)
                out["tries"].append({"request": req_id, "seed": seed, "ok": ok, "why": why, "seconds": secs,
                                     "calls": [[n, a] for n, a in calls], "final_text": text[:300]})
                print(f"  {model:<20} seed={seed} {req_id:<13} {'PASS' if ok else 'FAIL'} {secs:>6}s {why}", flush=True)
    except Exception as e:
        out["error"] = f"run failed: {e}"
    finally:
        try:  # unload so the next model has the memory
            post("/api/generate", {"model": model, "keep_alive": 0})
        except Exception:
            pass
    tries = out["tries"]
    out["correct"] = sum(t["ok"] for t in tries)
    out["avg_seconds"] = round(sum(t["seconds"] for t in tries) / len(tries), 2) if tries else None
    out["per_request"] = {r: sum(t["ok"] for t in tries if t["request"] == r) for r, _ in REQUESTS}
    return out


def decide(results):
    passing = sorted([r for r in results if not r.get("error") and r["correct"] >= PASS_MARK],
                     key=lambda r: r["avg_seconds"])
    if passing:
        return {"target": passing[0]["model"], "backup": passing[1]["model"] if len(passing) > 1 else None,
                "note": "" if len(passing) > 1 else "only one model passed; no backup meets the pass mark"}
    best = max((r for r in results if not r.get("error")), key=lambda r: (r["correct"], -r["avg_seconds"]), default=None)
    return {"target": best["model"] if best else None, "backup": None,
            "note": "NO MODEL PASSED: best scorer chosen; flag the risk"}


def main():
    models = sys.argv[1:] or CANDIDATES
    print(f"Bake-off: {models}, {len(REQUESTS)} requests x {TRIES} tries, pass mark {PASS_MARK}/{TRIES * len(REQUESTS)}")
    results = []
    for m in models:
        print(f"== {m}", flush=True)
        results.append(bake(m))
    decision = decide(results)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    path = Path(__file__).parent / "results" / f"bakeoff-{stamp}.json"
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps({"timestamp": stamp, "num_ctx": NUM_CTX, "tries": TRIES, "pass_mark": PASS_MARK,
                                "results": results, "decision": decision}, indent=2))
    print("\n| Model | Correct /15 | lookup | search+email | no tool | Avg s/request | Load s | Error |")
    print("|---|---|---|---|---|---|---|---|")
    for r in results:
        pr = r.get("per_request", {})
        print(f"| {r['model']} | {r.get('correct', 0)} | {pr.get('lookup', '-')}/5 | {pr.get('search_email', '-')}/5 | "
              f"{pr.get('no_tool', '-')}/5 | {r.get('avg_seconds')} | {r.get('load_seconds', '-')} | {r.get('error', '')} |")
    print(f"\nDecision: {decision}\nSaved: {path}")


if __name__ == "__main__":
    main()
