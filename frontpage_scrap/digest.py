"""Filter, sort, deduplicate, and render items as a digest."""

import json
from datetime import date, datetime, timezone
from email.utils import parsedate_to_datetime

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
