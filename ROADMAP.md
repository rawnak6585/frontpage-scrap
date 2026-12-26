# Roadmap

One small, shippable task per week. Check an item off when its pull request merges.

> Revised 2026-12-26 after a live test showed Reddit blocks/limits anonymous
> RSS requests from datacenter IPs (HTTP 404/429) and reportedly allows only
> about 1 anonymous request per minute. Feed resilience therefore comes
> before new features: a digest tool that cannot fetch posts has nothing
> to sort or render.

## Before Week 1

- [ ] Run the tool once from a home connection to confirm feeds work there.
      If they fail there too, add an optional free Reddit API key mode as a
      backup (see parking lot).

## Weekly tasks

- [ ] Week 1: Feed resilience — one combined request for all subreddits
      (`r/a+b+c/.rss`), polite pacing between requests, retry honoring
      rate-limit reset headers on HTTP 429, a descriptive User-Agent, and
      honest warnings so a partial digest never hides silently. Tests with
      a fake opener and a saved feed fixture.
- [ ] Week 2: Add the CI workflow (`.github/workflows/ci.yml`) so tests run
      automatically on every push and pull request. (Owner adds this via
      the GitHub web UI; workflow files need extra permission for apps.)
- [ ] Week 3: Read subreddits and keywords from a JSON config file
      (`examples/config.example.json`), CLI arguments override config.
- [ ] Week 4: Add `--since` filter to only include posts from the last N days.
- [ ] Week 5: Add a `--max-total` cap across all subreddits.
- [ ] Week 6: Add `--sort` option (newest first / oldest first) with tests.
- [ ] Week 7: Remember seen posts in a local SQLite file so digests only
      show new posts, with a `--show-seen` flag.
- [ ] Week 8: Export to JSON (`--format json`) for use in other tools.
- [ ] Week 9: Add HTML output (`--format html`) alongside Markdown.
- [ ] Week 10: Named topic profiles (e.g. `digest python-jobs`) with their
      own subreddits and include/exclude keywords, plus real sample output
      at the top of the README and a plain statement of Reddit's rate limits.
- [ ] Week 11: Release v0.2.0 with changelog once fetching and config are
      solid, instead of saving the release for the very end.
- [ ] Week 12: Example GitHub Action that posts a weekly digest as an issue.
      Test early whether feeds work from GitHub's IPs at all; decide where
      the seen-post SQLite state persists between runs. Note: bot-authored
      Action commits do not count toward the owner's contributions, and
      scheduled workflows in inactive public repos are disabled after
      60 days.

## Ideas parking lot

- Optional Reddit API backend for users who have free API credentials
  (becomes a priority if home-connection feeds also fail)
- Keyword highlighting in the digest
- Per-subreddit keyword rules

## Cut

- Colored terminal output — decoration before the core is proven.
