# Roadmap

One small, shippable task per week. Check an item off when its pull request merges.

## Weekly tasks

- [ ] Week 1: Add `--sort` option (newest first / oldest first) with tests
- [ ] Week 2: Read subreddits and keywords from a JSON config file (`examples/config.example.json`)
- [ ] Week 3: Add HTML output (`--format html`) alongside Markdown
- [ ] Week 4: Remember seen posts in a local SQLite file so digests only show new posts
- [ ] Week 5: Add `--since` filter to only include posts from the last N days
- [ ] Week 6: Support multireddit-style combined feeds and a `--user-agent` option
- [ ] Week 7: Add a `--max-total` cap across all subreddits
- [ ] Week 8: Pretty terminal output with colors when stdout is a TTY
- [ ] Week 9: Export to JSON (`--format json`) for use in other tools
- [ ] Week 10: Retry with backoff when a feed request fails, with tests using a fake opener
- [ ] Week 11: Add example GitHub Action that posts a weekly digest as an issue
- [ ] Week 12: Release v0.2.0 with changelog and updated README screenshots/examples

## Ideas parking lot

- Optional PRAW backend for users who have Reddit API credentials
- Keyword highlighting in the digest
- Per-subreddit keyword rules
