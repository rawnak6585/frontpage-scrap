"""Command line interface: python -m reddit_digest --help"""

import argparse
import sys
from pathlib import Path

from .digest import dedupe, filter_keywords, render_markdown
from .feed import fetch_posts, parse_feed
from .models import Post

SAMPLE_FEED = """<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
  <entry>
    <title>Showcase: I built a tiny Python CLI this weekend</title>
    <link href="https://www.reddit.com/r/python/comments/example1/"/>
    <author><name>/u/example_dev</name></author>
    <updated>2026-01-01T10:00:00+00:00</updated>
    <content>A small Python project with tests and a README.</content>
  </entry>
  <entry>
    <title>Weekly discussion thread</title>
    <link href="https://www.reddit.com/r/python/comments/example2/"/>
    <author><name>/u/moderator</name></author>
    <updated>2026-01-01T09:00:00+00:00</updated>
    <content>Ask anything about Python here.</content>
  </entry>
</feed>
"""


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="reddit-digest",
        description="Build a Markdown digest from public subreddit feeds. No API key needed.",
    )
    parser.add_argument("subreddits", nargs="*", help="Subreddits to read, e.g. python opensource")
    parser.add_argument("-k", "--keyword", action="append", default=[], help="Only keep posts matching this keyword (repeatable)")
    parser.add_argument("-n", "--limit", type=int, default=10, help="Max posts per subreddit (default: 10)")
    parser.add_argument("-o", "--output", help="Write the digest to this file instead of stdout")
    parser.add_argument("--sample", action="store_true", help="Use bundled sample data instead of the network")
    return parser


def collect_posts(args) -> list[Post]:
    if args.sample:
        return parse_feed(SAMPLE_FEED, "python")
    posts: list[Post] = []
    for subreddit in args.subreddits:
        try:
            posts.extend(fetch_posts(subreddit, limit=args.limit))
        except Exception as error:  # keep going if one subreddit fails
            print(f"warning: could not fetch r/{subreddit}: {error}", file=sys.stderr)
    return posts


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not args.sample and not args.subreddits:
        parser.error("give at least one subreddit, or use --sample")

    posts = dedupe(filter_keywords(collect_posts(args), args.keyword))
    markdown = render_markdown(posts)

    if args.output:
        Path(args.output).write_text(markdown, encoding="utf-8")
        print(f"Wrote {len(posts)} posts to {args.output}")
    else:
        print(markdown)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
