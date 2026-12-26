# Roadmap — 2-Week Sprint

Goal: finish the whole project within two weeks (2026-12-27 to 2027-01-09),
one shippable piece per day. Check an item off when its pull request merges.

> Revised 2026-12-26 after a live test showed Reddit blocks/limits anonymous
> RSS requests from datacenter IPs (HTTP 404/429) and reportedly allows only
> about 1 anonymous request per minute. Feed resilience therefore comes
> before new features: a digest tool that cannot fetch posts has nothing
> to sort or render.

## Sprint plan

- [ ] Day 1 (Dec 27): Run the tool once from a home connection to confirm
      feeds work there. Add the CI workflow (`.github/workflows/ci.yml`)
      via the GitHub web UI so tests run on every push and pull request.
      If home feeds fail too, plan an optional free Reddit API key mode.
- [ ] Days 2–3 (Dec 28–29): Feed resilience — one combined request for all
      subreddits (`r/a+b+c/.rss`), polite pacing between requests, retry
      honoring rate-limit reset headers on HTTP 429, a descriptive
      User-Agent, and honest warnings so a partial digest never hides
      silently. Tests with a fake opener and a saved feed fixture.
- [ ] Day 4 (Dec 30): JSON config file (`examples/config.example.json`,
      CLI arguments override config), `--since` filter, and `--max-total`
      cap across all subreddits.
- [ ] Day 5 (Dec 31): `--sort` option (newest/oldest first) and JSON
      export (`--format json`), both with tests.
- [ ] Day 6 (Jan 1): Remember seen posts in a local SQLite file so digests
      only show new posts, with a `--show-seen` flag.
- [ ] Day 7 (Jan 2): HTML output (`--format html`), named topic profiles
      (e.g. `digest python-jobs`) with include/exclude keywords, real
      sample output at the top of the README, and a plain statement of
      Reddit's rate limits.
- [ ] Days 8–10 (Jan 3–5): Polish — edge cases, error messages, extra
      tests, README/CONTRIBUTING cleanup.
- [ ] Days 11–14 (Jan 6–9): Buffer for surprises, then release v0.2.0
      with a changelog. Done.

## Optional, only if time and Reddit allow

- Example GitHub Action that posts a weekly digest as an issue. Feeds may
  not work from GitHub's IPs at all, and bot-authored Action commits do
  not count toward the owner's contributions, so this never blocks the
  finish line.
- Optional Reddit API backend for users with free API credentials
  (becomes a priority only if home-connection feeds also fail).
- Keyword highlighting and per-subreddit keyword rules.

## Cut

- Colored terminal output — decoration before the core is proven.
