"""Fetch and parse public Reddit RSS (Atom) feeds.

No API key or account is needed: every subreddit exposes a public feed at
https://www.reddit.com/r/<name>/.rss
"""

import re
import urllib.request
import xml.etree.ElementTree as ET

from .models import Post

ATOM = "{http://www.w3.org/2005/Atom}"
USER_AGENT = "reddit-digest/0.1 (public open-source project)"
_SUBREDDIT_RE = re.compile(r"^[A-Za-z0-9_]{2,21}$")


def validate_subreddit(name: str) -> str:
    """Return a clean subreddit name or raise ValueError."""
    cleaned = name.strip().removeprefix("r/").strip("/")
    if not _SUBREDDIT_RE.match(cleaned):
        raise ValueError(f"Invalid subreddit name: {name!r}")
    return cleaned


def feed_url(subreddit: str) -> str:
    return f"https://www.reddit.com/r/{validate_subreddit(subreddit)}/.rss"


def fetch_feed(subreddit: str, timeout: float = 15.0) -> str:
    """Download one subreddit feed as text."""
    request = urllib.request.Request(feed_url(subreddit), headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read().decode("utf-8", errors="replace")


def _text(entry, tag: str) -> str:
    element = entry.find(f"{ATOM}{tag}")
    return (element.text or "").strip() if element is not None else ""


def parse_feed(xml_text: str, subreddit: str) -> list[Post]:
    """Parse an Atom feed into Post objects. Malformed entries are skipped."""
    root = ET.fromstring(xml_text)
    posts: list[Post] = []
    for entry in root.findall(f"{ATOM}entry"):
        title = _text(entry, "title")
        link_el = entry.find(f"{ATOM}link")
        url = link_el.get("href", "").strip() if link_el is not None else ""
        if not title or not url:
            continue
        author_el = entry.find(f"{ATOM}author/{ATOM}name")
        author = (author_el.text or "").strip() if author_el is not None else ""
        posts.append(
            Post(
                title=title,
                url=url,
                subreddit=validate_subreddit(subreddit),
                author=author.removeprefix("/u/"),
                published=_text(entry, "updated") or _text(entry, "published"),
                summary=re.sub(r"<[^>]+>", "", _text(entry, "content"))[:280].strip(),
            )
        )
    return posts


def fetch_posts(subreddit: str, limit: int = 10) -> list[Post]:
    return parse_feed(fetch_feed(subreddit), subreddit)[:limit]
