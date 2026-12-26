# Reddit Digest

Turn public subreddit feeds into a clean Markdown digest — **no Reddit API key, no account, no dependencies** (Python standard library only).

Built as a friendly open-source project to learn in public and contribute to every week. Small, well-tested, and easy to extend.

## Quick start

```bash
git clone https://github.com/rawnak6585/reddit-digest.git
cd reddit-digest

# Try it offline with bundled sample data
python -m reddit_digest --sample

# Real digest from public feeds
python -m reddit_digest python opensource learnprogramming

# Only keep posts matching keywords, and save to a file
python -m reddit_digest python -k project -k release -o digest.md
```

Example output:

```markdown
# Reddit Digest — 2026-01-01

## r/python

- [Showcase: I built a tiny Python CLI this weekend](https://www.reddit.com/r/python/comments/example1/) by u/example_dev
```

## How it works

Every subreddit exposes a public Atom feed at `https://www.reddit.com/r/<name>/.rss`. Reddit Digest fetches those feeds, parses them with the standard library, filters by your keywords, removes duplicates, and renders Markdown grouped by subreddit.

Please be a good citizen: keep request rates low, use a descriptive user agent (already set), and respect Reddit's terms and each community's rules. This tool only reads public feeds; it never posts, votes, or logs in.

## Development

```bash
pip install -e ".[dev]"
pytest -q
```

## Contributing

Weekly contributions welcome — see [CONTRIBUTING.md](CONTRIBUTING.md) and the [ROADMAP.md](ROADMAP.md) for small, ready-to-pick tasks. Good first issues are labelled on GitHub.

## License

MIT — see [LICENSE](LICENSE).
