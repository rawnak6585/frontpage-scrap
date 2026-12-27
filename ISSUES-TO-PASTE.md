# Issue updates to paste on GitHub

For each issue: open it, click the **…** menu (or Edit) on the title/body,
replace with the text below, and save. Issue #5 does not change.

---

## Issue #6 — new title

Days 2-3: Feed engine with categories (Tech, Politics, Memes, YouTube)

## Issue #6 — new body

Pivot note (2026-12-27): the Day 1 home-connection test returned the same
HTTP 404 as the datacenter test. Reddit ended RSS support in November 2026,
so subreddit feeds are gone for everyone. This project is now Daily Digest:
everyday news from many sites, separated into categories, using open
RSS/Atom feeds. X is not a source (no feed, pay-per-use API, scraping breaks
its rules).

Build the feed engine:

- Fetch any RSS/Atom feed URL, not just Reddit
- Built-in category presets: Tech, Politics, Memes, YouTube, made of open
  feeds (news sites, Hacker News, Lemmy, blogs, YouTube channels — every
  channel has a feed at youtube.com/feeds/videos.xml?channel_id=UC...)
- Before parsing, check the response really is a feed (content-type or XML
  body). If it is an HTML challenge/block page, fail loudly with a clear
  warning instead of silently printing an empty digest
- Polite pacing between requests; on HTTP 429, wait according to the
  rate-limit reset header and retry, with a cap on total waits
- Descriptive User-Agent
- Honest warnings: a partial digest must say which sources failed and why

Acceptance criteria:

- `python -m reddit_digest --category tech` prints real tech items grouped
  under a Tech heading
- Tests use a fake opener and saved response fixtures (ok, 404, 429 with
  headers, 200 HTML challenge), so contributors never hit a live site
- A simulated HTML challenge produces a clear warning, not an empty digest

---

## Issue #2 — new title

Day 4: JSON config for your own categories, --since and --max-total

## Issue #2 — new body

Support `--config examples/config.example.json` so users can define their
own categories and sources without typing them every run, e.g.:

```json
{
  "categories": {
    "tech": ["https://news.ycombinator.com/rss"],
    "youtube": ["https://www.youtube.com/feeds/videos.xml?channel_id=UC..."]
  },
  "keywords": ["python", "release"],
  "limit_per_source": 10
}
```

Also add a `--since` filter (only items newer than a given time) and a
`--max-total` cap across all categories.

Acceptance criteria:

- Config file sets categories, sources, keywords and limit
- Command-line arguments override config values
- Tests cover loading a config and CLI override behavior

---

## Issue #1 — new title

Day 5: --sort option and JSON export

## Issue #1 — new body

Add a `--sort` option to the CLI so the digest can list items newest-first
or oldest-first, and a JSON export (`--format json`) so other tools can
consume the digest.

Acceptance criteria:

- `python -m reddit_digest --sample --sort oldest` works
- `python -m reddit_digest --sample --format json` prints valid JSON grouped
  by category
- Sorting/export logic has unit tests
- README updated with the new options

---

## Issue #4 — new title

Day 6: Remember seen items so digests only show new ones

## Issue #4 — new body

Store seen item URLs in a local SQLite file and skip them on later runs,
with a `--show-seen` flag to disable filtering. This is what makes it a
daily digest: every morning you only see what is new since yesterday.

Acceptance criteria:

- Second run with the same feeds shows no already-seen items
- Database file is gitignored and created automatically
- Tests use a temporary database

---

## Issue #3 — new title

Day 7: HTML page with category sections and README sample output

## Issue #3 — new body

Add `--format html` alongside the default Markdown output: the digest as a
simple standalone web page with one section per category (Tech, Politics,
Memes, YouTube, ...). This is the first version of the everyday-news site.

Acceptance criteria:

- `python -m reddit_digest --sample --format html` prints a valid
  standalone HTML page with a section per category
- Item titles are HTML-escaped
- Tests cover the HTML renderer
- README shows real sample output near the top

---

## Issue #5 — unchanged

Day 1 CI workflow. No edit needed; just add the workflow file as described
in the issue.
