"""Filter, sort, deduplicate, and render items as a digest."""

import html
import json
from datetime import date, datetime, timezone
from email.utils import parsedate_to_datetime
from urllib.parse import urlparse

from .models import Item


def filter_keywords(
    items: list[Item],
    include: list[str] | None = None,
    exclude: list[str] | None = None,
) -> list[Item]:
    """Keep items matching any include keyword, drop any matching exclude.

    Matching is case-insensitive and looks at the title and summary.
    An empty include list keeps everything (before exclusions).
    """
    include_needles = [k.lower() for k in (include or []) if k.strip()]
    exclude_needles = [k.lower() for k in (exclude or []) if k.strip()]

    def text_of(item: Item) -> str:
        return f"{item.title} {item.summary}".lower()

    kept = []
    for item in items:
        text = text_of(item)
        if include_needles and not any(n in text for n in include_needles):
            continue
        if any(n in text for n in exclude_needles):
            continue
        kept.append(item)
    return kept


def dedupe(items: list[Item]) -> list[Item]:
    """Drop duplicate URLs, keeping the first occurrence and original order."""
    seen: set[str] = set()
    unique: list[Item] = []
    for item in items:
        if item.url not in seen:
            seen.add(item.url)
            unique.append(item)
    return unique


def render_markdown(items: list[Item], today: date | None = None) -> str:
    """Render items grouped by category, in the order categories first appear."""
    today = today or date.today()
    lines = [f"# Frontpage Scrap — {today.isoformat()}", ""]
    if not items:
        lines.append("No items matched today. Try different categories or keywords.")
        lines.append("")
        return "\n".join(lines)

    by_category: dict[str, list[Item]] = {}
    for item in items:
        by_category.setdefault(item.category, []).append(item)

    for category, category_items in by_category.items():
        lines.append(f"## {category}")
        lines.append("")
        for item in category_items:
            lines.append(f"- [{item.title}]({item.url}) — {item.source}")
        lines.append("")
    return "\n".join(lines)


def parse_published(value: str) -> datetime | None:
    """Parse a feed date (RSS or Atom style), or return None.

    RSS dates look like "Sun, 27 Dec 2026 10:00:00 GMT"; Atom dates
    look like "2026-12-27T10:00:00Z". Both become aware datetimes.
    """
    text = (value or "").strip()
    if not text:
        return None
    try:
        parsed = parsedate_to_datetime(text)
    except (TypeError, ValueError):
        parsed = None
    if parsed is None:
        try:
            parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
        except ValueError:
            return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed


def filter_since(items: list[Item], since: date) -> list[Item]:
    """Keep only items published on or after ``since``.

    Items with no readable date are dropped: we cannot prove they
    are new enough, and silently keeping them would break the promise.
    """
    kept = []
    for item in items:
        published = parse_published(item.published)
        if published is not None and published.date() >= since:
            kept.append(item)
    return kept


def sort_items(items: list[Item], order: str) -> list[Item]:
    """Sort by published date, newest or oldest first.

    Items with no readable date go last either way, keeping their
    original relative order.
    """
    if order not in ("newest", "oldest"):
        raise ValueError(f"Unknown sort order {order!r}; use 'newest' or 'oldest'.")
    dated = [(parse_published(item.published), index, item) for index, item in enumerate(items)]
    with_dates = [entry for entry in dated if entry[0] is not None]
    without_dates = [entry[2] for entry in dated if entry[0] is None]
    with_dates.sort(key=lambda entry: (entry[0], -entry[1]), reverse=(order == "newest"))
    if order == "oldest":
        with_dates.sort(key=lambda entry: (entry[0], entry[1]))
    return [entry[2] for entry in with_dates] + without_dates


def render_json(items: list[Item], today: date | None = None) -> str:
    """Render items as JSON grouped by category, for other programs."""
    today = today or date.today()
    by_category: dict[str, list[dict]] = {}
    for item in items:
        by_category.setdefault(item.category, []).append(
            {
                "title": item.title,
                "url": item.url,
                "source": item.source,
                "author": item.author,
                "published": item.published,
                "summary": item.summary,
            }
        )
    payload = {
        "date": today.isoformat(),
        "total": len(items),
        "categories": by_category,
    }
    return json.dumps(payload, indent=2, ensure_ascii=False)


def render_html(items: list[Item], today: date | None = None) -> str:
    """Render items as a standalone HTML page, grouped by category.

    Everything from a feed is escaped before it goes into the page, so a
    title containing "<script>" shows up as text instead of running. Only
    http/https links become clickable; anything else is shown as plain text.
    The styling is inline, so the one file works anywhere with no extras.
    """
    today = today or date.today()
    by_category: dict[str, list[Item]] = {}
    for item in items:
        by_category.setdefault(item.category, []).append(item)

    lines = [
        "<!DOCTYPE html>",
        '<html lang="en">',
        "<head>",
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        f"<title>Frontpage Scrap — {today.isoformat()}</title>",
        "<style>",
        "body { font-family: Georgia, 'Times New Roman', serif; margin: 2rem auto;",
        "       max-width: 44rem; padding: 0 1rem; line-height: 1.5; color: #1a1a1a;",
        "       background: #fdfcf8; }",
        "h1 { font-size: 1.8rem; border-bottom: 3px double #1a1a1a; padding-bottom: .4rem; }",
        "h2 { font-size: 1.25rem; margin-top: 2rem; text-transform: uppercase;",
        "     letter-spacing: .05em; }",
        "ul { list-style: none; padding: 0; }",
        "li { margin: .6rem 0; }",
        "a { color: #1a1a1a; text-decoration-color: #b08d3c; }",
        ".source { color: #666; font-size: .9rem; }",
        ".summary { color: #444; margin: .15rem 0 0; }",
        "</style>",
        "</head>",
        "<body>",
        f"<h1>Frontpage Scrap — {today.isoformat()}</h1>",
    ]
    if not items:
        lines.append("<p>No items matched today. Try different categories or keywords.</p>")
    for category, category_items in by_category.items():
        lines.append(f"<h2>{html.escape(category)}</h2>")
        lines.append("<ul>")
        for item in category_items:
            title = html.escape(item.title)
            if urlparse(item.url).scheme in ("http", "https"):
                link = f'<a href="{html.escape(item.url, quote=True)}">{title}</a>'
            else:
                link = title
            lines.append(f"<li>{link} "
                         f'<span class="source">— {html.escape(item.source)}</span>')
            if item.summary:
                lines.append(f'<p class="summary">{html.escape(item.summary)}</p>')
            lines.append("</li>")
        lines.append("</ul>")
    lines += ["</body>", "</html>", ""]
    return "\n".join(lines)
