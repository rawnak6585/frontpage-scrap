"""Day 6: SQLite seen-item tracking and --show-seen flag."""

import json
from pathlib import Path

from frontpage_scrap import cli
from frontpage_scrap.models import Item
from frontpage_scrap.store import SeenStore


def make_item(title: str, url: str) -> Item:
    return Item(
        title=title,
        url=url,
        category="Tech",
        source="Example",
        published="2026-12-29T09:00:00Z",
    )


def test_seen_store_creates_db_and_filters_seen_items(tmp_path):
    db_path = tmp_path / "nested" / "seen.db"
    assert not db_path.exists()

    first = make_item("First story", "https://example.com/1")
    second = make_item("Second story", "https://example.com/2")
    third = make_item("Third story", "https://example.com/3")

    with SeenStore(db_path) as store:
        assert db_path.exists()
        assert store.filter_unseen([first, second]) == [first, second]
        assert store.mark_seen([first, second]) == 2
        # Marking the same items again is idempotent.
        assert store.mark_seen([first, second]) == 0

    # A new SeenStore instance reads persisted state from disk.
    with SeenStore(db_path) as store:
        unseen = store.filter_unseen([first, second, third])
        assert unseen == [third]


def test_cli_second_run_skips_seen_and_show_seen_disables_filtering(tmp_path, capsys):
    db_path = tmp_path / "seen.db"

    # First run shows all sample items and records them.
    assert cli.main(["--sample", "--format", "json", "--db", str(db_path)]) == 0
    first_payload = json.loads(capsys.readouterr().out)
    assert first_payload["total"] == 5
    assert db_path.exists()

    # Second run with the same database shows no already-seen items.
    assert cli.main(["--sample", "--format", "json", "--db", str(db_path)]) == 0
    second_payload = json.loads(capsys.readouterr().out)
    assert second_payload["total"] == 0
    assert second_payload["categories"] == {}

    # --show-seen disables filtering and shows everything again.
    assert (
        cli.main(["--sample", "--format", "json", "--db", str(db_path), "--show-seen"])
        == 0
    )
    third_payload = json.loads(capsys.readouterr().out)
    assert third_payload["total"] == 5


def test_cli_feed_run_only_shows_new_items_on_later_runs(tmp_path, monkeypatch, capsys):
    db_path = tmp_path / "daily.db"
    feed_batches = [
        [make_item("Day 1 story", "https://example.com/day1")],
        [make_item("Day 1 story", "https://example.com/day1")],
        [
            make_item("Day 1 story", "https://example.com/day1"),
            make_item("Day 2 story", "https://example.com/day2"),
        ],
    ]

    def fake_collect(args, sleep=None):
        return feed_batches.pop(0)

    monkeypatch.setattr(cli, "collect_items", fake_collect)

    assert cli.main(["https://example.com/feed.xml", "--db", str(db_path)]) == 0
    out1 = capsys.readouterr().out
    assert "Day 1 story" in out1

    assert cli.main(["https://example.com/feed.xml", "--db", str(db_path)]) == 0
    out2 = capsys.readouterr().out
    assert "Day 1 story" not in out2
    assert "No items matched" in out2

    assert cli.main(["https://example.com/feed.xml", "--db", str(db_path)]) == 0
    out3 = capsys.readouterr().out
    assert "Day 1 story" not in out3
    assert "Day 2 story" in out3


def test_cli_max_total_only_marks_shown_items_seen(tmp_path, capsys):
    db_path = tmp_path / "capped.db"

    assert (
        cli.main(
            ["--sample", "--format", "json", "--max-total", "2", "--db", str(db_path)]
        )
        == 0
    )
    p1 = json.loads(capsys.readouterr().out)
    assert p1["total"] == 2

    # Remaining 3 unseen items appear on the next run.
    assert cli.main(["--sample", "--format", "json", "--db", str(db_path)]) == 0
    p2 = json.loads(capsys.readouterr().out)
    assert p2["total"] == 3


def test_gitignore_ignores_db_files():
    gitignore = Path(__file__).parent.parent / ".gitignore"
    lines = [line.strip() for line in gitignore.read_text(encoding="utf-8").splitlines()]
    assert "*.db" in lines
