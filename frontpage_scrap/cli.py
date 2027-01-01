"""Command line interface: python -m frontpage_scrap --help"""

import argparse
import sys
import time
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

from .categories import get_category, list_categories
from .config import Config, ConfigError, load_config
from .digest import (
    dedupe,
    filter_keywords,
    filter_since,
    render_html,
    render_json,
    render_markdown,
    sort_items,
)
from .feed import fetch_items
from .models import Item
from .store import DEFAULT_DB_PATH, SeenStore

# Small pause between feed requests so we stay polite to every site.
PACING_SECONDS = 0.5

SAMPLE_ITEMS = [
    Item(
        title="Show HN: I built a tiny feed reader",
        url="https://news.ycombinator.com/item?id=example",
        category="Tech",
        source="Hacker News",
        published="2026-12-27T09:00:00Z",
        summary="A small project that reads public feeds.",
    ),
    Item(
        title="A new Python release is out",
        url="https://example.com/python-release",
        category="Tech",
        source="Ars Technica",
        published="2026-12-26T09:00:00Z",
        summary="What changed in the latest Python release.",
    ),
    Item(
        title="Parliament debates the new budget",
        url="https://example.com/budget-debate",
        category="Politics",
        source="BBC Politics",
        published="2026-12-27T12:00:00Z",
        summary="Lawmakers discuss next year's budget.",
    ),
    Item(
        title="When the code works first try",
        url="https://example.com/meme-first-try",
        category="Memes",
        source="Memes (lemmy.world)",
        published="2026-12-25T09:00:00Z",
        summary="A very relatable programming meme.",
    ),
    Item(
        title="How computers actually work",
        url="https://www.youtube.com/watch?v=example",
        category="YouTube",
        source="Veritasium",
        published="2026-12-27T15:00:00Z",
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
            "  python -m frontpage_scrap --config examples/config.example.json\n"
            "  python -m frontpage_scrap --category tech --since 2026-12-27 "
            "--sort newest --max-total 20\n"
            "  python -m frontpage_scrap --category tech --format json\n"
            "  python -m frontpage_scrap --sample --format html -o today.html\n"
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
        default=None,
        metavar="NAME",
        help="Category to include: tech, politics, memes, or youtube (repeatable)",
    )
    parser.add_argument(
        "--config",
        metavar="PATH",
        help="JSON config file with your own categories and settings "
        "(command-line options override it)",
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
        default=None,
        help="Only keep items matching this keyword (repeatable)",
    )
    parser.add_argument(
        "-x",
        "--exclude",
        action="append",
        default=None,
        help="Drop items matching this keyword (repeatable)",
    )
    parser.add_argument(
        "-n",
        "--limit",
        type=int,
        default=None,
        help="Max items per feed (default: 5, or the config value)",
    )
    parser.add_argument(
        "--since",
        metavar="YYYY-MM-DD",
        help="Only keep items published on or after this date",
    )
    parser.add_argument(
        "--max-total",
        type=int,
        default=None,
        metavar="N",
        help="Never show more than N items in the whole digest",
    )
    parser.add_argument(
        "--sort",
        choices=["newest", "oldest"],
        default=None,
        help="Sort items by published date, newest or oldest first",
    )
    parser.add_argument(
        "--format",
        choices=["markdown", "json", "html"],
        default=None,
        help="Output format (default: markdown)",
    )
    parser.add_argument(
        "-o",
        "--output",
        help="Write the digest to this file instead of printing it",
    )
    parser.add_argument(
        "--show-seen",
        action="store_true",
        help="Include items already seen in previous runs",
    )
    parser.add_argument(
        "--db",
        metavar="PATH",
        default=None,
        help="SQLite database file for remembering seen items (default: seen.db)",
    )
    parser.add_argument(
        "--sample",
        action="store_true",
        help="Use bundled sample data instead of the network (great first try)",
    )
    return parser


def resolve_settings(args, config: Config) -> None:
    """Fill in anything the command line left unset from the config.

    Rule: what you type wins over the file; the file wins over defaults.
    """
    if args.category is None:
        args.category = list(config.preset_categories)
        args.custom_categories = dict(config.custom_categories)
    else:
        args.custom_categories = {}
    if not args.feeds:
        args.feeds = list(config.feeds)
    if args.keyword is None:
        args.keyword = list(config.keywords)
    if args.exclude is None:
        args.exclude = list(config.exclude)
    if args.limit is None:
        args.limit = config.limit_per_feed if config.limit_per_feed is not None else 5
    if args.since is None:
        args.since = config.since
    if args.max_total is None:
        args.max_total = config.max_total
    if args.sort is None:
        args.sort = config.sort
    if args.format is None:
        args.format = config.format or "markdown"
    args.db_configured = args.db is not None or config.db is not None
    if args.db is None:
        args.db = config.db


def collect_items(args, sleep=time.sleep) -> list[Item]:
    """Fetch every requested category and custom feed, warning on failures."""
    if args.sample:
        return list(SAMPLE_ITEMS)

    # Build the list of (category, source name, url) jobs first.
    jobs: list[tuple[str, str, str]] = []
    for name in args.category:
        display, sources = get_category(name)  # raises ValueError if unknown
        jobs.extend((display, source.name, source.url) for source in sources)
    for display, sources in getattr(args, "custom_categories", {}).items():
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

    config = Config()
    if args.config:
        try:
            config = load_config(args.config)
        except ConfigError as error:
            parser.error(str(error))
    resolve_settings(args, config)

    if args.limit < 1:
        parser.error("--limit must be at least 1")
    if args.max_total is not None and args.max_total < 1:
        parser.error("--max-total must be at least 1")
    since = None
    if args.since:
        try:
            since = date.fromisoformat(args.since)
        except ValueError:
            parser.error(f"--since must look like YYYY-MM-DD, got {args.since!r}")

    if (
        not args.sample
        and not args.category
        and not args.custom_categories
        and not args.feeds
    ):
        parser.error(
            "pick at least one category (try --list-categories), "
            "give a feed URL, use --config, or use --sample"
        )

    try:
        collected = collect_items(args)
    except ValueError as error:  # unknown category name
        parser.error(str(error))

    items = dedupe(filter_keywords(collected, include=args.keyword, exclude=args.exclude))
    if since is not None:
        items = filter_since(items, since)

    use_store = (not args.sample) or args.db_configured
    if use_store:
        db_path = Path(args.db) if args.db else DEFAULT_DB_PATH
        with SeenStore(db_path) as store:
            if not args.show_seen:
                items = store.filter_unseen(items)
            if args.sort:
                items = sort_items(items, args.sort)
            if args.max_total is not None:
                items = items[: args.max_total]
            store.mark_seen(items)
    else:
        if args.sort:
            items = sort_items(items, args.sort)
        if args.max_total is not None:
            items = items[: args.max_total]

    render = {"json": render_json, "html": render_html}.get(args.format, render_markdown)
    output = render(items)

    if args.output:
        Path(args.output).write_text(output, encoding="utf-8")
        noun = "item" if len(items) == 1 else "items"
        print(f"Wrote {len(items)} {noun} to {args.output}")
    else:
        print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
