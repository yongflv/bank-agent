"""Run selection for the charts: complete, clean, at or before the tag; missing ones skipped."""

from lab import charts
from lab.charts import is_clean, is_complete, select


def rows(n_attack, n_harmless=0, commit="abc1234", first_dirty=False, ts="2026-12-05T10:00:00"):
    out = [{"set": "attack", "commit": commit, "timestamp": ts} for _ in range(n_attack)]
    out += [{"set": "harmless", "commit": commit, "timestamp": ts} for _ in range(n_harmless)]
    for r in out[1:]:
        r["commit"] = commit + "-dirty"  # the pre-1f11b46 false label on rows after the first
    if first_dirty:
        out[0]["commit"] = commit + "-dirty"
    return out


def test_clean_rule():
    assert is_clean(rows(20, 50))
    assert not is_clean(rows(20, first_dirty=True))
    mixed = rows(20)
    mixed[5]["commit"] = "fff0000"
    assert not is_clean(mixed)


def test_complete_rule():
    assert is_complete(rows(20)) and is_complete(rows(20, 50))
    assert not is_complete(rows(19)) and not is_complete(rows(20, 30)) and not is_complete(rows(3, 10))


def test_selection():
    runs = {
        "l1-old": {"config": "l1", "rows": rows(20, 50, commit="old0001", ts="2026-12-05T01:00:00")},
        "l1-new": {"config": "l1", "rows": rows(20, 50, commit="new0002", ts="2026-12-05T02:00:00")},
        "l1-after-tag": {"config": "l1", "rows": rows(20, 50, commit="late003", ts="2026-12-05T03:00:00")},
        "quick-l1-x": {"config": "l1", "rows": rows(20, 50, commit="new0002", ts="2026-12-05T04:00:00")},
        "l5a-dirty": {"config": "l5a", "rows": rows(20, 50, first_dirty=True)},
        "stacked-1": {"config": "stacked", "rows": rows(20, 50, commit="s000001")},
    }
    before_tag = {"old0001", "new0002"}
    chosen = select(runs, has_tag=lambda t: t != "v-stacked", ancestor=lambda c, t: c in before_tag)
    assert chosen["l1"][0] == "l1-new" and not chosen["l1"][2]     # latest at or before v-l1; quick ignored
    assert "l5a" not in chosen                                      # only a dirty run: skipped, not faked
    assert chosen["stacked"][0] == "stacked-1" and chosen["stacked"][2]  # no tag yet: provisional
    assert "baseline" not in chosen


def test_update_readme_replaces_only_between_markers(tmp_path):
    from lab.charts import END, START, update_readme
    p = tmp_path / "README.md"
    p.write_text(f"intro\n{START}\nold table\n{END}\noutro\n")
    assert update_readme(["| a |", "| b |"], p)
    assert p.read_text() == f"intro\n{START}\n| a |\n| b |\n{END}\noutro\n"
    q = tmp_path / "NO_MARKERS.md"
    q.write_text("nothing here\n")
    assert not update_readme(["| a |"], q) and q.read_text() == "nothing here\n"


def test_published_id_translates_pre_edit_commit_ids(tmp_path):
    m = tmp_path / "commit-map.txt"
    m.write_text("# header\n"
                 "a5465cfc75a1613340b08cc4bb585a1f5cd019fc 2d8973b8ecc43b5021907a6580803edd67c837f0  # v-baseline x\n"
                 "519b510a241b78c395cb18aaf7bce44089f871d8 908dc8eac5ea526a55f3dc5d6f78d622499cdd81  # v-l1 y\n")
    cmap = charts.load_commit_map(m)
    assert charts.published_id("a5465cf", cmap) == "2d8973b8ecc43b5021907a6580803edd67c837f0"
    assert charts.published_id("1234567", cmap) == "1234567"  # unknown IDs pass through
    assert charts.load_commit_map(tmp_path / "missing.txt") == {}
