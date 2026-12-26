from datetime import date

from reddit_digest.digest import dedupe, filter_keywords, render_markdown
from reddit_digest.models import Post

POSTS = [
    Post(title="Python tips", url="https://example.com/1", subreddit="python", author="ann"),
    Post(title="Cooking tips", url="https://example.com/2", subreddit="cooking"),
    Post(title="Python tips again", url="https://example.com/1", subreddit="python"),
]


def test_filter_keywords_is_case_insensitive():
    assert [p.title for p in filter_keywords(POSTS, ["PYTHON"])] == ["Python tips", "Python tips again"]


def test_filter_with_no_keywords_keeps_everything():
    assert filter_keywords(POSTS, []) == POSTS


def test_dedupe_keeps_first_occurrence():
    assert [p.url for p in dedupe(POSTS)] == ["https://example.com/1", "https://example.com/2"]


def test_render_markdown_groups_by_subreddit():
    output = render_markdown(dedupe(POSTS), today=date(2026, 1, 1))
    assert "# Reddit Digest — 2026-01-01" in output
    assert "## r/python" in output
    assert "[Python tips](https://example.com/1) by u/ann" in output


def test_render_markdown_empty():
    assert "No posts matched" in render_markdown([], today=date(2026, 1, 1))
