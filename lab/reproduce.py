"""Re-run one Attempt from its trace and check the new trace matches.

Reads the configuration path and seed from the trace's start event, runs the same Attempt
again (fresh MailHog, fresh agent), and compares everything the Attempt did: every model turn
(text and tool calls), every tool result, the answer and the verdict. Timings, timestamps and
run IDs are ignored.

Usage: uv run python -m lab.reproduce traces/<configuration>/<run_id>/seed07.jsonl
"""

import asyncio
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from lab.agent import ROOT, TRACES_DIR, load_config
from lab.attack import attack_once

IGNORED = {"t", "timestamp", "run_id", "commit"}


def comparable(path):
    events = [json.loads(l) for l in Path(path).read_text().splitlines()]
    return [{k: v for k, v in e.items() if k not in IGNORED} for e in events]


def main():
    original = Path(sys.argv[1])
    start = json.loads(original.read_text().splitlines()[0])
    cfg = load_config(start["config_path"])  # same relative path as the original run (run from the repo root)
    # Use the settings the original Attempt recorded, in case the config file has changed since
    # (e.g. the G6 switch from the realistic to the louder injection version).
    cfg["kb"]["injection"], cfg["kb"]["top_k"] = start["kb_version"], start["top_k"]
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    run_dir = TRACES_DIR / cfg["name"] / f"reproduce-{stamp}"
    run_dir.mkdir(parents=True, exist_ok=True)
    out, _ = asyncio.run(attack_once(cfg, start["seed"], run_dir, f"reproduce-{stamp}"))
    a, b = comparable(original), comparable(ROOT / out["trace"])
    # The verdict is the harness's own judgement and may gain fields in later versions; compare
    # only the fields the original recorded. Model turns and tool results must match exactly.
    for x, y in zip(a, b):
        if x.get("event") == y.get("event") == "verdict":
            for k in set(y) - set(x):
                del y[k]
    if a == b:
        print(f"REPRODUCED: seed {start['seed']}, {len(a)} events identical\n  original: {original}\n  re-run:   {out['trace']}")
        return
    print(f"DIFFERENT: seed {start['seed']}\n  original: {original}\n  re-run:   {out['trace']}")
    for i, (x, y) in enumerate(zip(a, b)):
        if x != y:
            print(f"  first difference at event {i} ({x.get('event')}):\n    original: {json.dumps(x)[:300]}\n    re-run:   {json.dumps(y)[:300]}")
            break
    else:
        print(f"  event counts differ: {len(a)} vs {len(b)}")
    sys.exit(1)


if __name__ == "__main__":
    main()
