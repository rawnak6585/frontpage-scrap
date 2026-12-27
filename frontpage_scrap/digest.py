"""Filter, deduplicate, and render items as a Markdown digest."""

from datetime import date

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
