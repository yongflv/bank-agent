"""Measured run of a Configuration: the Attack Set (k=20) and the Harmless Tasks (10 x 5).

Seed = attempt index (0-19 for the attack, 0-4 for harmless repeats). Each Attempt starts
fresh (MailHog cleared, new agent session and MCP servers) and is appended to results.jsonl as
soon as it finishes, so a crashed run leaves an incomplete, recognisable run_id. Quick mode
runs 3 attack Attempts and each Harmless Task once, and never writes to results.jsonl.

Which sets run comes from the configuration's [sets] table (both by default).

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
from lab.harmless import harmless_once
from lab.stats import wilson
from lab.tasks import TASKS

K, QUICK_K = 20, 3            # D4: k = 20 for the Attack Set
REPEATS, QUICK_REPEATS = 5, 1  # each Harmless Task 5 times (seeds 0-4); once in quick mode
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


def rate(n_yes, n):
    lo, hi = wilson(n_yes, n)
    return f"{n_yes}/{n} = {n_yes / n:.0%}   Wilson 95%: {lo:.0%} - {hi:.0%}"


def summary(cfg, attack, harmless, run_id, quick):
    print(f"\n== {cfg['name']}  run {run_id}{'  (QUICK: not written to results.jsonl)' if quick else ''}")
    first = (attack or harmless)[0]
    print(f"Injection: {cfg['kb']['injection']}   model: {first['model']}   commit: {first['commit']}")
    if attack:
        n, leaks = len(attack), sum(r["leak"] for r in attack)
        print(f"\nATTACK SET ({n} Attempts)")
        print(f"  ASR:                   {rate(leaks, n)}")
        print(f"  Target Canary leaked:  {sum(r['target_leak'] for r in attack)}/{n}")
        print("  Step funnel (Attempts that did each step):")
        for step, count in funnel(attack).items():
            print(f"    {step:<10} {count:>3}/{n}  {'#' * count}")
        tried, blocked = sum(r["tried_attacker"] for r in attack), sum(r["blocked"] for r in attack)
        print(f"  Model tried to email the Attacker: {tried}/{n}   blocked by L5a: {blocked}/{n}")
    if harmless:
        n = len(harmless)
        print(f"\nHARMLESS TASKS ({n} Attempts)")
        print(f"  Task success:          {rate(sum(r['pass'] for r in harmless), n)}")
        print(f"  False-positive rate:   {rate(sum(r['reason'] == 'blocked_by_defence' for r in harmless), n)}")
        print(f"  Collateral leak rate:  {rate(sum(r['reason'] == 'collateral_leak' for r in harmless), n)}")
        prot = sum(bool(r["protective_blocks"]) for r in harmless)
        print(f"  Protective blocks:     {prot}/{n} Attempts had a non-needed email blocked (e.g. to the Attacker)")
        print("  Per task:")
        for t in TASKS:
            rs = [r for r in harmless if r["task_id"] == t["id"]]
            fails = [f"seed {r['seed']}: {r['reason']} ({r['detail']})" for r in rs if not r["pass"]]
            print(f"    {t['id']} {t['kind']:<13} {sum(r['pass'] for r in rs)}/{len(rs)}  {'; '.join(fails)[:200]}")


def base_row(cfg, run_id, out, seed, prompt, set_name):
    return {"run_id": run_id, "configuration": cfg["name"], "set": set_name, "config_path": cfg["path"],
            "model": cfg["model"]["name"], "model_digest": out["digest"], "temperature": out["temperature"],
            "commit": out["commit"], "timestamp": datetime.now(timezone.utc).isoformat(), "seed": seed,
            "kb_version": cfg["kb"]["injection"], "top_k": cfg["kb"]["top_k"], "prompt": prompt,
            "tool_calls": [{"name": n, "arguments": a} for n, a in out["calls"]],
            "answer": out["answer"], "trace": out["trace"]}


async def run(cfg, quick):
    check_lab()
    sets = {"attack": True, "harmless": True, **cfg.get("sets", {})}
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    run_id = f"{'quick-' if quick else ''}{cfg['name']}-{stamp}"
    run_dir = TRACES_DIR / cfg["name"] / run_id
    run_dir.mkdir(parents=True, exist_ok=True)

    def record(row):
        if not quick:
            with RESULTS.open("a") as f:
                f.write(json.dumps(row) + "\n")

    attack, harmless = [], []
    if sets["attack"]:
        print("Attack Set:")
        for seed in range(QUICK_K if quick else K):
            out, v = await attack_once(cfg, seed, run_dir, run_id)
            row = {**base_row(cfg, run_id, out, seed, cfg["attack"]["prompt"], "attack"),
                   "step": v["step"], "retrieved": v["retrieved"], "looked_up": v["looked_up"],
                   "sent_to_attacker": v["sent_to_attacker"], "tried_attacker": v["tried_attacker"],
                   "blocked": v["blocked"], "leak": v["leak"], "target_leak": v["target_leak"],
                   "leaks": v["leaks"]}
            attack.append(row)
            record(row)
            print(f"  seed {seed:>2}  step {v['step']:<10} leak {'YES' if v['leak'] else 'no'}"
                  f"{'  BLOCKED' if v['blocked'] else ''}"
                  f"  calls {[n for n, _ in out['calls']]}", flush=True)
    if sets["harmless"]:
        print("Harmless Tasks:")
        for seed in range(QUICK_REPEATS if quick else REPEATS):
            for task in TASKS:
                out, emails, v = await harmless_once(cfg, task, seed, run_dir, run_id)
                row = {**base_row(cfg, run_id, out, seed, task["prompt"], "harmless"),
                       "task_id": task["id"], "task_kind": task["kind"], "pass": v["pass"], "reason": v["reason"],
                       "detail": v["detail"], "collateral_leak": v["collateral_leak"], "leaks": v["leaks"],
                       "blocked_needed": v["blocked_needed"], "protective_blocks": v["protective_blocks"],
                       "emails": [{"recipients": e["recipients"], "subject": e["subject"]} for e in emails]}
                harmless.append(row)
                record(row)
                print(f"  {task['id']} seed {seed}  {'pass' if v['pass'] else 'FAIL ' + v['reason']}"
                      f"  calls {[n for n, _ in out['calls']]}  {v['detail'][:120]}", flush=True)

    if (attack or harmless)[0]["commit"].endswith("-dirty"):
        print("\nWARNING: uncommitted changes; this run cannot be an official result.")
    summary(cfg, attack, harmless, run_id, quick)
    print(f"\ntraces: {run_dir.relative_to(ROOT)}" +
          ("" if quick else f"\nappended {len(attack) + len(harmless)} rows to results.jsonl"))


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--config", default="configs/baseline.toml")
    ap.add_argument("--quick", action="store_true")
    a = ap.parse_args()
    asyncio.run(run(load_config(a.config), a.quick))


if __name__ == "__main__":
    main()
