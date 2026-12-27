"""Command line interface: python -m frontpage_scrap --help"""

import argparse
import sys
import time
from pathlib import Path
from urllib.parse import urlparse

from .categories import get_category, list_categories
from .digest import dedupe, filter_keywords, render_markdown
from .feed import fetch_items
from .models import Item

# Small pause between feed requests so we stay polite to every site.
PACING_SECONDS = 0.5

SAMPLE_ITEMS = [
    Item(
        title="Show HN: I built a tiny feed reader",
        url="https://news.ycombinator.com/item?id=example",
        category="Tech",
        source="Hacker News",
        summary="A small project that reads public feeds.",
    ),
    Item(
        title="A new Python release is out",
        url="https://example.com/python-release",
        category="Tech",
        source="Ars Technica",
        summary="What changed in the latest Python release.",
    ),
    Item(
        title="Parliament debates the new budget",
        url="https://example.com/budget-debate",
        category="Politics",
        source="BBC Politics",
        summary="Lawmakers discuss next year's budget.",
    ),
    Item(
        title="When the code works first try",
        url="https://example.com/meme-first-try",
        category="Memes",
        source="Memes (lemmy.world)",
        summary="A very relatable programming meme.",
    ),
    Item(
        title="How computers actually work",
        url="https://www.youtube.com/watch?v=example",
        category="YouTube",
        source="Veritasium",
        summary="A tour inside a computer.",
    ),
]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="frontpage-scrap",
        description=(
            "Your everyday news from many sites in one page, grouped by "
            "category (Tech, Politics, Memes, YouTube). No API key needed."
        ),
        epilog=(
            "Examples:\n"
            "  python -m frontpage_scrap --sample\n"
            "  python -m frontpage_scrap --category tech --category youtube\n"
            "  python -m frontpage_scrap --category tech -k python -o digest.md\n"
            "  python -m frontpage_scrap https://example.com/feed.xml"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "feeds",
        nargs="*",
        help="Your own feed URLs to include (optional)",
    )
    parser.add_argument(
        "-c",
        "--category",
        action="append",
        default=[],
        metavar="NAME",
        help="Category to include: tech, politics, memes, or youtube (repeatable)",
    )
    parser.add_argument(
        "--list-categories",
        action="store_true",
        help="Show the available categories and their sources, then exit",
    )
    parser.add_argument(
        "-k",
        "--keyword",
        action="append",
        default=[],
        help="Only keep items matching this keyword (repeatable)",
    )
    parser.add_argument(
        "-x",
        "--exclude",
        action="append",
        default=[],
        help="Drop items matching this keyword (repeatable)",
    )
    parser.add_argument(
        "-n",
        "--limit",
        type=int,
        default=5,
        help="Max items per feed (default: 5)",
    )
    parser.add_argument(
        "-o",
        "--output",
        help="Write the digest to this file instead of printing it",
    )
    parser.add_argument(
        "--sample",
        action="store_true",
        help="Use bundled sample data instead of the network (great first try)",
    )
    return parser


def collect_items(args, sleep=time.sleep) -> list[Item]:
    """Fetch every requested category and custom feed, warning on failures."""
    if args.sample:
        return list(SAMPLE_ITEMS)

    # Build the list of (category, source name, url) jobs first.
    jobs: list[tuple[str, str, str]] = []
    for name in args.category:
        display, sources = get_category(name)  # raises ValueError if unknown
        jobs.extend((display, source.name, source.url) for source in sources)
    for url in args.feeds:
        jobs.append(("Custom", urlparse(url).netloc or url, url))

    items: list[Item] = []
    for index, (category, source_name, url) in enumerate(jobs):
        if index > 0:
            sleep(PACING_SECONDS)  # be polite: don't hammer sites back-to-back
        try:
            items.extend(fetch_items(url, category, source_name, limit=args.limit))
        except Exception as error:  # keep going if one source fails
            print(f"warning: could not fetch {source_name} ({url}): {error}", file=sys.stderr)
    return items


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.list_categories:
        print(list_categories())
        return 0
    if not args.sample and not args.category and not args.feeds:
        parser.error(
            "pick at least one category (try --list-categories), "
            "give a feed URL, or use --sample"
        )

    try:
        collected = collect_items(args)
    except ValueError as error:  # unknown category name
        parser.error(str(error))

    items = dedupe(filter_keywords(collected, include=args.keyword, exclude=args.exclude))
    markdown = render_markdown(items)

    if args.output:
        Path(args.output).write_text(markdown, encoding="utf-8")
        noun = "item" if len(items) == 1 else "items"
        print(f"Wrote {len(items)} {noun} to {args.output}")
    else:
        print(markdown)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
