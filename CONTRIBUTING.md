# Contributing to Daily Digest

Thanks for stopping by! This project is intentionally small so that one
contribution can be finished in a single sitting.

Daily Digest collects everyday news from many sites into one page, separated
into categories (Tech, Politics, Memes, YouTube, …) using open RSS/Atom
feeds. It started life as a Reddit digest; when Reddit ended RSS support in
November 2026, the project pivoted to sources that still publish feeds.

## Setup

```bash
git clone https://github.com/rawnak6585/reddit-digest.git
cd reddit-digest
pip install -e ".[dev]"
pytest -q
```

## Picking a task

- Check the **good first issue** label on GitHub.
- Or pick the next unchecked item in [ROADMAP.md](ROADMAP.md).
- Comment on the issue before starting so work is not duplicated.

## Making a change

1. Create a branch: `git checkout -b feat/short-description`
2. Keep the change small and focused — one feature or fix per pull request.
3. Add or update tests in `tests/` for any behavior change. Feed tests use
   saved fixtures and a fake opener — never hit a live site from a test.
4. Run `pytest -q` and the sample smoke test: `python -m reddit_digest --sample`
5. Open a pull request describing what changed and why.

## Ground rules

- Standard library only for runtime code; dev tools go in the `dev` extra.
- Open feeds only: no scraping sites that publish no feed, and respect each
  source's terms and rate limits.
- Never commit secrets, tokens, `.env` files, or personal data.
- Be kind in issues and reviews. We are all learning.
