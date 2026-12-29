"""Day 4-5: config file, --since, --max-total, --sort, JSON export."""

import json
from datetime import date
from pathlib import Path

import pytest

from frontpage_scrap.cli import main
from frontpage_scrap.config import ConfigError, load_config, parse_config
from frontpage_scrap.digest import filter_since, parse_published, render_json, sort_items
from frontpage_scrap.models import Item


def make_item(title, published="", category="Tech"):
    return Item(
        title=title,
        url=f"https://example.com/{title}",
        category=category,
        source="Example",
        published=published,
    )


def test_config_with_own_categories_and_sources():
    config = parse_config(
        {
            "categories": {
                "Tech": [{"name": "Hacker News", "url": "https://news.ycombinator.com/rss"}],
                "My Picks": ["https://example.com/feed.xml"],
            },
            "keywords": ["python"],
            "exclude": ["crypto"],
            "limit_per_feed": 3,
            "max_total": 20,
            "sort": "newest",
        }
    )
    assert config.custom_categories["Tech"][0].name == "Hacker News"
    assert config.custom_categories["My Picks"][0].url == "https://example.com/feed.xml"
    assert config.keywords == ["python"]
    assert config.exclude == ["crypto"]
    assert config.limit_per_feed == 3
    assert config.max_total == 20
    assert config.sort == "newest"


def test_config_with_preset_category_list():
    config = parse_config({"categories": ["tech", "youtube"], "limit_per_source": 2})
    assert config.preset_categories == ["tech", "youtube"]
    assert config.limit_per_feed == 2


def test_config_rejects_bad_shapes():
    with pytest.raises(ConfigError):
        parse_config({"categories": "tech"})
    with pytest.raises(ConfigError):
        parse_config({"limit_per_feed": "three"})
    with pytest.raises(ConfigError):
        parse_config({"sort": "random"})


def test_load_config_missing_file_is_friendly(tmp_path):
    with pytest.raises(ConfigError):
        load_config(tmp_path / "nope.json")


def test_example_config_file_loads():
    example = Path(__file__).parent.parent / "examples" / "config.example.json"
    config = load_config(example)
    assert "Tech" in config.custom_categories
    assert config.limit_per_feed == 3


def test_cli_arguments_override_config(tmp_path, capsys):
    config_path = tmp_path / "my.json"
    config_path.write_text(
        json.dumps({"keywords": ["python"], "max_total": 1, "format": "json"}),
        encoding="utf-8",
    )
    # Config alone: keyword filter + cap of 1, JSON out.
    assert main(["--sample", "--config", str(config_path)]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["total"] == 1

    # Command line wins: different keyword and a bigger cap.
    assert (
        main(
            [
                "--sample",
                "--config",
                str(config_path),
                "-k",
                "budget",
                "--max-total",
                "5",
            ]
        )
        == 0
    )
    payload = json.loads(capsys.readouterr().out)
    assert payload["total"] == 1
    titles = [i["title"] for items in payload["categories"].values() for i in items]
    assert titles == ["Parliament debates the new budget"]


def test_parse_published_rss_and_atom():
    assert parse_published("Sun, 27 Dec 2026 10:00:00 GMT").date() == date(2026, 12, 27)
    assert parse_published("2026-12-27T10:00:00Z").date() == date(2026, 12, 27)
    assert parse_published("") is None
    assert parse_published("not a date") is None


def test_filter_since_keeps_new_enough_and_drops_undated():
    items = [
        make_item("old", "2026-12-25T09:00:00Z"),
        make_item("new", "2026-12-27T09:00:00Z"),
        make_item("undated"),
    ]
    kept = filter_since(items, date(2026, 12, 27))
    assert [item.title for item in kept] == ["new"]


def test_cli_since_and_max_total(capsys):
    assert main(["--sample", "--since", "2026-12-27", "--max-total", "2"]) == 0
    out = capsys.readouterr().out
    assert out.count("\n- [") == 2
    assert "When the code works first try" not in out  # Dec 25, too old


def test_sort_newest_and_oldest_undated_last():
    items = [
        make_item("middle", "2026-12-26T09:00:00Z"),
        make_item("undated"),
        make_item("newest", "2026-12-27T09:00:00Z"),
        make_item("oldest", "2026-12-25T09:00:00Z"),
    ]
    assert [i.title for i in sort_items(items, "newest")] == [
        "newest",
        "middle",
        "oldest",
        "undated",
    ]
    assert [i.title for i in sort_items(items, "oldest")] == [
        "oldest",
        "middle",
        "newest",
        "undated",
    ]


def test_cli_sort_oldest(capsys):
    assert main(["--sample", "--sort", "oldest"]) == 0
    out = capsys.readouterr().out
    assert out.index("When the code works first try") < out.index(
        "How computers actually work"
    )


def test_render_json_grouped_by_category():
    items = [
        make_item("one", "2026-12-27T09:00:00Z", category="Tech"),
        make_item("two", category="Memes"),
    ]
    payload = json.loads(render_json(items, today=date(2026, 12, 27)))
    assert payload["date"] == "2026-12-27"
    assert payload["total"] == 2
    assert payload["categories"]["Tech"][0]["title"] == "one"
    assert payload["categories"]["Memes"][0]["url"] == "https://example.com/two"


def test_cli_format_json(capsys):
    assert main(["--sample", "--format", "json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["total"] == 5
    assert set(payload["categories"]) == {"Tech", "Politics", "Memes", "YouTube"}
