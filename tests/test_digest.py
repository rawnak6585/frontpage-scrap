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


def test_render_html_groups_by_category_with_links():
    from frontpage_scrap.digest import render_html

    output = render_html(dedupe(ITEMS), today=date(2026, 12, 27))
    assert output.startswith("<!DOCTYPE html>")
    assert "<title>Frontpage Scrap — 2026-12-27</title>" in output
    assert "<h2>Tech</h2>" in output
    assert '<a href="https://example.com/1">Python tips</a>' in output
    assert output.index("<h2>Tech</h2>") < output.index("<h2>Memes</h2>")


def test_render_html_escapes_feed_text_and_unsafe_links():
    from frontpage_scrap.digest import render_html

    evil = [
        Item(
            title="<script>alert(1)</script>",
            url="javascript:alert(1)",
            category="Tech & <b>More</b>",
            source="Evil <Feed>",
            summary='Quotes "and" <tags>',
        )
    ]
    output = render_html(evil, today=date(2026, 12, 27))
    assert "<script>" not in output
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in output
    assert "javascript:" not in output
    assert "<h2>Tech &amp; &lt;b&gt;More&lt;/b&gt;</h2>" in output


def test_render_html_empty():
    from frontpage_scrap.digest import render_html

    assert "No items matched" in render_html([], today=date(2026, 12, 27))
