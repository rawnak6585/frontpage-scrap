# Contributing to Reddit Digest

Thanks for stopping by! This project is intentionally small so that one contribution can be finished in a single sitting — perfect for a weekly streak.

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
3. Add or update tests in `tests/` for any behavior change.
4. Run `pytest -q` and the sample smoke test: `python -m reddit_digest --sample`
5. Open a pull request describing what changed and why.

## Ground rules

- Standard library only for runtime code; dev tools go in the `dev` extra.
- Never commit secrets, tokens, `.env` files, or personal data.
- Be kind in issues and reviews. We are all learning.
