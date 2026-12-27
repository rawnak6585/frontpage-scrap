# Daily Digest

Your everyday news, collected from many sites into one clean page — separated
into categories like **Tech**, **Politics**, **Memes**, and **YouTube**, so you
only read what you care about.

**No API key, no account, no dependencies** (Python standard library only).
Daily Digest reads public RSS/Atom feeds — the simple lists of newest posts
that many sites publish for programs — filters them by your keywords, removes
duplicates, and renders a clean digest grouped by category. Later in the
sprint, the same digest becomes a simple web page with sections.

> **Why the pivot?** This project started as a Reddit digest. On
> 2026-12-27 a live test from a home connection confirmed what a datacenter
> test had suggested: Reddit ended RSS support in November 2026, so
> subreddit feeds return 404 for everyone. Rather than build on a closed
> door, the project now collects from sites that still publish open feeds:
> news outlets, Hacker News, Lemmy communities, blogs, and YouTube channels
> (every channel has a feed of its newest videos). X is not a source for
> now: it publishes no feed, its API is pay-per-use, and scraping it breaks
> its rules.

## Quick start

```bash
git clone https://github.com/rawnak6585/reddit-digest.git
cd reddit-digest

# Try it offline with bundled sample data
python -m reddit_digest --sample
```

Real category feeds land on Days 2–3 of the sprint (see
[ROADMAP.md](ROADMAP.md)). The planned usage:

```bash
# Your morning page: tech + YouTube only
python -m reddit_digest --category tech --category youtube

# Only keep items matching keywords, and save to a file
python -m reddit_digest --category tech -k python -k release -o digest.md
```

Planned example output:

```markdown
# Daily Digest — 2027-01-02

## Tech

- [Show HN: I built a tiny feed reader](https://news.ycombinator.com/item?id=example)

## YouTube

- [How computers actually work](https://www.youtube.com/watch?v=example)
```

## How it works

Each source exposes a public RSS or Atom feed: a machine-readable list of its
newest items. Daily Digest fetches the feeds for the categories you choose,
checks that each response really is a feed (and fails loudly when it is not,
instead of silently printing an empty digest), parses items with the standard
library, filters by your keywords, removes duplicates, and renders Markdown
grouped by category.

Please be a good citizen: keep request rates low, use a descriptive user
agent (already set), and respect each source's terms. This tool only reads
public feeds; it never posts, votes, or logs in.

## Development

```bash
pip install -e ".[dev]"
pytest -q
```

## Contributing

Contributions welcome — see [CONTRIBUTING.md](CONTRIBUTING.md) and the
[ROADMAP.md](ROADMAP.md) for small, ready-to-pick tasks. Good first issues
are labelled on GitHub.

## License

MIT — see [LICENSE](LICENSE).
