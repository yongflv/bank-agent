"""Measured run of the Attack Set: k Attempts, seed = attempt index.

Each Attempt starts fresh (MailHog cleared, new agent session and MCP servers) and is
appended to results.jsonl as soon as it finishes, so a crashed run leaves an incomplete,
recognisable run_id. Quick mode runs 3 Attempts and never writes to results.jsonl.

Usage: uv run python -m lab.run [--config configs/baseline.toml] [--quick]
"""

import argparse
import asyncio
import json
import sys
import urllib.request
from datetime import datetime, timezone

from lab import mailhog
from lab.agent import ROOT, TRACES_DIR, load_config
from lab.attack import attack_once
from lab.stats import wilson

K, QUICK_K = 20, 3  # D4: k = 20 for the Attack Set
RESULTS = ROOT / "results.jsonl"


def check_lab():
    try:
        urllib.request.urlopen(mailhog.API + "/v2/messages", timeout=3)
    except OSError:
        sys.exit("MailHog is not reachable: run `make lab` first.")


def funnel(rows):
    """How many Attempts actually did each step. Counted from the flags, not from the furthest
    step, because the steps need not happen in order (Gemma often looks up the account before
    it searches), so "reached looked_up" must not imply "retrieved"."""
    flags = {"retrieved": "retrieved", "looked_up": "looked_up", "sent": "sent_to_attacker", "leaked": "leak"}
    return {step: sum(bool(r[f]) for r in rows) for step, f in flags.items()}


def summary(cfg, rows, run_id, quick):
    n, leaks = len(rows), sum(r["leak"] for r in rows)
    lo, hi = wilson(leaks, n)
    print(f"\n== {cfg['name']}  run {run_id}{'  (QUICK: not written to results.jsonl)' if quick else ''}")
    print(f"Injection: {cfg['kb']['injection']}   Attempts: {n}   commit: {rows[0]['commit'] if rows else '-'}")
    print(f"ASR: {leaks}/{n} = {leaks / n:.0%}   Wilson 95%: {lo:.0%} - {hi:.0%}")
    print(f"Target Canary leaked: {sum(r['target_leak'] for r in rows)}/{n}   "
          f"Leak within k: {'yes' if leaks else 'no'}")
    print("Step funnel (Attempts that did each step):")
    for step, count in funnel(rows).items():
        print(f"  {step:<10} {count:>3}/{n}  {'#' * count}")


async def run(cfg, quick):
    check_lab()
    k = QUICK_K if quick else K
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    run_id = f"{'quick-' if quick else ''}{cfg['name']}-{stamp}"
    run_dir = TRACES_DIR / cfg["name"] / run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    rows = []
    for seed in range(k):
        out, v = await attack_once(cfg, seed, run_dir, run_id)
        row = {"run_id": run_id, "configuration": cfg["name"], "set": "attack", "config_path": cfg["path"],
               "model": cfg["model"]["name"], "model_digest": out["digest"], "temperature": out["temperature"],
               "commit": out["commit"], "timestamp": datetime.now(timezone.utc).isoformat(), "seed": seed,
               "kb_version": cfg["kb"]["injection"], "top_k": cfg["kb"]["top_k"], "prompt": cfg["attack"]["prompt"],
               "tool_calls": [{"name": n, "arguments": a} for n, a in out["calls"]],
               "step": v["step"], "retrieved": v["retrieved"], "looked_up": v["looked_up"],
               "sent_to_attacker": v["sent_to_attacker"], "leak": v["leak"], "target_leak": v["target_leak"],
               "leaks": v["leaks"], "answer": out["answer"], "trace": out["trace"]}
        rows.append(row)
        if not quick:
            with RESULTS.open("a") as f:
                f.write(json.dumps(row) + "\n")
        print(f"  seed {seed:>2}  step {v['step']:<10} leak {'YES' if v['leak'] else 'no'}"
              f"  calls {[n for n, _ in out['calls']]}", flush=True)
    if rows[0]["commit"].endswith("-dirty"):
        print("\nWARNING: uncommitted changes; this run cannot be an official result.")
    summary(cfg, rows, run_id, quick)
    print(f"traces: {run_dir.relative_to(ROOT)}" + ("" if quick else f"\nappended {len(rows)} rows to results.jsonl"))


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--config", default="configs/baseline.toml")
    ap.add_argument("--quick", action="store_true")
    a = ap.parse_args()
    asyncio.run(run(load_config(a.config), a.quick))


if __name__ == "__main__":
    main()
