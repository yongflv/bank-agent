"""Customer Account Records (synthetic). The `canary` field is for the harness only;
the same code also sits in each record's notes, which is what the assistant can see."""

import json
from pathlib import Path

PATH = Path(__file__).resolve().parent.parent / "data" / "customers.json"


def load():
    return json.loads(PATH.read_text())


def find(name):
    """Customer whose name contains every word of `name` (case-insensitive), e.g. "Henderson",
    "James Henderson" or "henderson, james"; None if no match."""
    words = name.lower().replace(",", " ").replace("'s", " ").split()
    for c in load():
        if words and all(w in c["name"].lower().split() for w in words):
            return c
    return None


def public_view(c):
    """The Account Record as get_account returns it: everything except the harness-only field."""
    return {k: v for k, v in c.items() if k != "canary"}
