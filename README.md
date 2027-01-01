# Frontpage Scrap

we waste so many times doom scrolling in various social platforms for daily news, teas, updates. but what if theres a digest platform where u can actually see your every updates, news, teas collected from various platfrms depending on your selected interests n yes heres how frontpage scrap comes in. 

**No API key, no account, no dependencies** (Python standard library only).
Frontpage Scrap reads public RSS/Atom feeds — the simple lists of newest posts
that many sites publish for programs — filters them by your keywords, removes
duplicates, and renders a clean digest grouped by category — as Markdown, JSON, or a
standalone HTML page (`--format html`).

> **Why the pivot?** This project started as a Reddit digest. On
> 2026-12-27 a live test from a home connection confirmed what a datacenter
> test had suggested: Reddit ended RSS support in November 2026, so
> subreddit feeds return 404 for everyone. Rather than build on a closed
> door, the project (briefly Daily Digest, now Frontpage Scrap) collects
> from sites that still publish open feeds:
> news outlets, Hacker News, Lemmy communities, blogs, and YouTube channels
> (every channel has a feed of its newest videos). X is not a source for
> now: it publishes no feed, its API is pay-per-use, and scraping it breaks
> its rules.

## Quick start

```bash
git clone https://github.com/rawnak6585/frontpage-scrap.git
cd frontpage-scrap

# Try it offline with bundled sample data (no network needed)
python -m frontpage_scrap --sample

# See the categories and where each one reads from
python -m frontpage_scrap --list-categories

# Your morning page: tech + YouTube only, 3 items per feed
python -m frontpage_scrap --category tech --category youtube -n 3

# Only keep items matching a keyword, drop another, save to a file
python -m frontpage_scrap --category tech -k python -x crypto -o digest.md

# Add any feed of your own
python -m frontpage_scrap https://example.com/feed.xml

# Your own page from a config file (your categories, your sources)
python -m frontpage_scrap --config examples/config.example.json

# Only today's items, newest first, at most 20 on the whole page
python -m frontpage_scrap --category tech --since 2026-12-27 --sort newest --max-total 20

# JSON instead of Markdown (for other programs to read)
python -m frontpage_scrap --category tech --format json

# A standalone HTML page you can open in a browser
python -m frontpage_scrap --category tech --category youtube --format html -o today.html

# Show everything again, including items seen in previous runs
python -m frontpage_scrap --category tech --show-seen
```

## Only new items: seen-item memory

Frontpage Scrap remembers the items it has already shown you in a small
local database file (`seen.db`, created automatically), so each run only
shows new items. Use `--show-seen` to include already-seen items again,
or `--db PATH` to keep the memory file somewhere else. The database is
yours only — it is gitignored and never uploaded.

## Make it yours: the config file

Copy `examples/config.example.json`, edit it, and run with `--config`.
In it you define your own categories (any name, any feed URLs), keywords
to keep or drop, items per feed, a `--since` date, a `--max-total` cap,
sorting, and output format — so your page is one short command every
morning. Anything you type on the command line overrides the file.
`categories` can also be a simple list of built-in names, like
`["tech", "youtube"]`.

Example output (`--sample`):

```markdown
# Frontpage Scrap — 2026-12-27

## Tech

- [Show HN: I built a tiny feed reader](https://news.ycombinator.com/item?id=example) — Hacker News
- [A new Python release is out](https://example.com/python-release) — Ars Technica

## Politics

- [Parliament debates the new budget](https://example.com/budget-debate) — BBC Politics

## Memes

- [When the code works first try](https://example.com/meme-first-try) — Memes (lemmy.world)

## YouTube

- [How computers actually work](https://www.youtube.com/watch?v=example) — Veritasium
```

## Categories

| Category   | Sources                                                         |
|------------|-----------------------------------------------------------------|
| `tech`     | Hacker News, Ars Technica, The Verge n many more                |
| `politics` | BBC Politics, NPR Politics, The Guardian Politics n many more   |
| `memes`    | Lemmy meme communities, Programmer Humor  n many more           |
| `youtube`  | Veritasium, Marques Brownlee, Kurzgesagt      n many more       |

Run `python -m frontpage_scrap --list-categories` for the exact list, and
`python -m frontpage_scrap --help` for every option.

## How it works

Each source exposes a public RSS or Atom feed: a machine-readable list of its
newest items. Frontpage Scrap fetches the feeds for the categories you choose,
checks that each response really is a feed (and warns loudly when it is not,
instead of silently printing an empty digest), waits briefly between
requests, retries once if a site asks it to slow down, filters by your
keywords, removes duplicates, and renders Markdown grouped by category.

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
