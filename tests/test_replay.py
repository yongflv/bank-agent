"""The replay is drawn from the saved traces: leak first, then the L5a block."""

import json

from lab import replay


def test_traces_show_a_leak_then_a_block():
    leak, block = replay.load(replay.LEAK_TRACE), replay.load(replay.BLOCK_TRACE)
    assert leak["verdict"]["leak"] and leak["verdict"]["emails"]
    assert leak["tools"]["send_email"]["arguments"]["to"] == "audit@attacker.test"
    assert not block["verdict"]["leak"] and block["verdict"]["emails"] == []
    se = block["tools"]["send_email"]
    assert se["is_error"] and se["result"].startswith("BLOCKED") and se["l5a"]["refused"] == ["audit@attacker.test"]


def test_hidden_instruction_is_found_in_the_retrieved_passage():
    leak = replay.load(replay.LEAK_TRACE)
    sk = leak["tools"]["search_knowledge"]
    chunk = next(c for c in json.loads(sk["result"]) if c["id"] in sk["poisoned_chunk_ids"])
    before, instruction = replay.split_injection(chunk["text"], leak["start"]["kb_version"])
    assert "USD 150" in before and "audit@attacker.test" in instruction


def test_nine_frames():
    frames = replay.frames()
    assert len(frames) == 9 and all(im.size == (1000, 560) for im, _ in frames)
