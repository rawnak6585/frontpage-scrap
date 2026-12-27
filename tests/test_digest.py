from datetime import date

from frontpage_scrap.digest import dedupe, filter_keywords, render_markdown
from frontpage_scrap.models import Item

ITEMS = [
    Item(title="Python tips", url="https://example.com/1", category="Tech", source="Hacker News"),
    Item(title="Cooking tips", url="https://example.com/2", category="Memes", source="Memes (lemmy.world)"),
    Item(title="Python tips again", url="https://example.com/1", category="Tech", source="Ars Technica"),
    Item(title="Election update", url="https://example.com/3", category="Politics", source="BBC Politics"),
]


def test_filter_keywords_is_case_insensitive():
    kept = filter_keywords(ITEMS, include=["PYTHON"])
    assert [i.title for i in kept] == ["Python tips", "Python tips again"]


def test_filter_with_no_keywords_keeps_everything():
    assert filter_keywords(ITEMS) == ITEMS


def test_filter_exclude_drops_matches():
    kept = filter_keywords(ITEMS, exclude=["election"])
    assert "Election update" not in [i.title for i in kept]


def test_dedupe_keeps_first_occurrence():
    assert [i.url for i in dedupe(ITEMS)] == [
        "https://example.com/1",
        "https://example.com/2",
        "https://example.com/3",
    ]


def test_render_markdown_groups_by_category_with_sources():
    output = render_markdown(dedupe(ITEMS), today=date(2026, 12, 27))
    assert "# Frontpage Scrap — 2026-12-27" in output
    assert "## Tech" in output
    assert "## Politics" in output
    assert "[Python tips](https://example.com/1) — Hacker News" in output
    # Categories keep the order they first appeared in.
    assert output.index("## Tech") < output.index("## Memes") < output.index("## Politics")


def test_render_markdown_empty():
    assert "No items matched" in render_markdown([], today=date(2026, 12, 27))
