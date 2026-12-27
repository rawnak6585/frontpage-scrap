# Roadmap — 2-Week Sprint

Goal: finish the whole project within two weeks (2026-12-27 to 2027-01-09),
one shippable piece per day. Check an item off when its pull request merges.

> **Pivot, 2026-12-27.** This project started as a Reddit digest. Day 1's
> home-connection test returned the same HTTP 404 as the earlier datacenter
> test, and research confirmed why: Reddit ended RSS support in November
> 2026, so subreddit feeds are gone for everyone — not blocked, removed.
> The project is now **Daily Digest**: everyday news collected from many
> sites into one page, separated into categories (Tech, Politics, Memes,
> YouTube, and more) using open RSS/Atom feeds. X is deliberately not a
> source: it publishes no feed, its API is pay-per-use with no free read
> tier, and scraping it breaks its rules. A fragile per-account workaround
> may be tried as an optional extra at the end, never as the foundation.

## Sprint plan

- [x] Day 1 (Dec 27): Home-connection test — done. `--sample` works; the
      real Reddit fetch returned 404, proving Reddit RSS is gone. Decision:
      pivot to a multi-source category digest. Still to do today: add the
      CI workflow (`.github/workflows/ci.yml`) via the GitHub web UI so
      tests run on every push and pull request.
- [ ] Days 2–3 (Dec 28–29): Feed engine — fetch any RSS/Atom feed URL,
      with built-in category presets (Tech, Politics, Memes, YouTube) made
      of open feeds (news sites, Hacker News, Lemmy, blogs, YouTube
      channels). Check each response really is a feed (content-type / XML)
      and fail loudly instead of printing an empty digest. Polite pacing,
      retry honoring rate-limit headers on HTTP 429, descriptive
      User-Agent, honest warnings naming any source that failed. Tests use
      a fake opener and saved response fixtures (ok, 404, 429, HTML
      challenge) so contributors never need to hit a live site.
- [ ] Day 4 (Dec 30): JSON config file (`examples/config.example.json`)
      where users define their own categories and sources; CLI arguments
      override config. `--since` filter and `--max-total` cap.
- [ ] Day 5 (Dec 31): `--sort` option (newest/oldest first) and JSON
      export (`--format json`), both with tests.
- [ ] Day 6 (Jan 1): Remember seen items in a local SQLite file so
      digests only show new ones, with a `--show-seen` flag.
- [ ] Day 7 (Jan 2): HTML output (`--format html`) — the digest as a
      simple web page with one section per category. Real sample output at
      the top of the README.
- [ ] Days 8–10 (Jan 3–5): Polish — more sources per category, edge
      cases, error messages, extra tests, README/CONTRIBUTING cleanup,
      rename the package/repo from `reddit-digest` to match the new name.
- [ ] Days 11–14 (Jan 6–9): Buffer for surprises, then release v0.2.0
      with a changelog. Done.

## Optional, only if time allows

- Example GitHub Action that builds the digest page on a schedule. Note
  that bot-authored Action commits do not count toward the owner's
  contributions, so this never blocks the finish line.
- An optional X section via a per-account feed workaround, clearly marked
  fragile, only if it can be done without breaking X's rules.
- Keyword highlighting and per-category keyword rules.

## Cut

- Colored terminal output — decoration before the core is proven.
- Scraping sites that publish no feed — fragile and often against their
  rules. Open feeds only.
