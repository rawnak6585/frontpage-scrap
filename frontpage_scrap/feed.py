"""Fetch and parse RSS 2.0 and Atom feeds.

Only public feeds are read — no account, no API key, no scraping.
If a site answers with something that is not a feed (for example an
HTML error or challenge page), we raise a clear error instead of
silently pretending the digest is empty.
"""

import html
import re
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET

from . import __version__
from .models import Item

ATOM = "{http://www.w3.org/2005/Atom}"
DC = "{http://purl.org/dc/elements/1.1/}"
USER_AGENT = f"frontpage-scrap/{__version__} (public open-source project)"
FEED_CONTENT_TYPES = ("xml", "rss", "atom")
MAX_RETRY_WAIT = 30.0  # seconds; never wait longer than this for one retry


class FeedError(Exception):
    """Raised when a URL does not return a readable feed."""


def _check_is_feed(url: str, content_type: str, body: str) -> None:
    """Fail loudly if the response is not feed XML.

    Some sites answer bots with an HTML page and HTTP 200. Without this
    check that would look like "no news today", which is misleading.
    """
    head = body.lstrip()[:200].lower()
    looks_like_html = head.startswith("<!doctype html") or head.startswith("<html")
    type_says_feed = any(word in content_type.lower() for word in FEED_CONTENT_TYPES)
    looks_like_feed = head.startswith("<?xml") or head.startswith("<rss") or head.startswith("<feed")
    if looks_like_html or not (type_says_feed or looks_like_feed):
        raise FeedError(
            f"{url} did not return a feed (content-type: {content_type or 'unknown'}). "
            "The site may have moved its feed or be blocking automated readers."
        )


def fetch_feed(url, timeout=15.0, opener=None, sleep=time.sleep) -> str:
    """Download one feed as text, retrying once on HTTP 429 / 5xx.

    `opener` and `sleep` can be swapped in tests so they never touch
    the network or actually wait.
    """
    opener = opener or urllib.request.urlopen
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    for attempt in (1, 2):
        try:
            with opener(request, timeout=timeout) as response:
                content_type = response.headers.get_content_type()
                body = response.read().decode("utf-8", errors="replace")
            _check_is_feed(url, content_type, body)
            return body
        except urllib.error.HTTPError as error:
            retryable = error.code == 429 or error.code >= 500
            if attempt == 2 or not retryable:
                raise FeedError(f"{url} returned HTTP {error.code}") from error
            wait = _retry_after_seconds(error)
            sleep(min(wait, MAX_RETRY_WAIT))
    raise AssertionError("unreachable")  # pragma: no cover


def _retry_after_seconds(error: urllib.error.HTTPError) -> float:
    """How long the server asked us to wait (Retry-After header), default 2s."""
    header = error.headers.get("Retry-After") if error.headers else None
    try:
        return max(0.0, float(header))
    except (TypeError, ValueError):
        return 2.0


def _clean(text: str) -> str:
    """Strip HTML tags and tidy whitespace from feed text."""
    without_tags = re.sub(r"<[^>]+>", " ", text or "")
    return re.sub(r"\s+", " ", html.unescape(without_tags)).strip()


def _child_text(element, *tags: str) -> str:
    for tag in tags:
        child = element.find(tag)
        if child is not None and child.text and child.text.strip():
            return _clean(child.text)
    return ""


def parse_feed(xml_text: str, category: str, source: str) -> list[Item]:
    """Parse RSS 2.0 or Atom XML into Items. Broken entries are skipped."""
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError as error:
        raise FeedError(f"Could not parse feed from {source}: {error}") from error

    if root.tag == "rss":
        return _parse_rss(root, category, source)
    if root.tag == f"{ATOM}feed":
        return _parse_atom(root, category, source)
    raise FeedError(f"Feed from {source} is neither RSS nor Atom (root tag: {root.tag})")


def _parse_rss(root, category: str, source: str) -> list[Item]:
    items = []
    for entry in root.findall("./channel/item"):
        title = _child_text(entry, "title")
        url = _child_text(entry, "link")
        if not title or not url:
            continue
        items.append(
            Item(
                title=title,
                url=url,
                category=category,
                source=source,
                author=_child_text(entry, f"{DC}creator", "author"),
                published=_child_text(entry, "pubDate"),
                summary=_child_text(entry, "description")[:280],
            )
        )
    return items


def _parse_atom(root, category: str, source: str) -> list[Item]:
    items = []
    for entry in root.findall(f"{ATOM}entry"):
        title = _child_text(entry, f"{ATOM}title")
        url = _atom_link(entry)
        if not title or not url:
            continue
        author_el = entry.find(f"{ATOM}author/{ATOM}name")
        author = _clean(author_el.text) if author_el is not None and author_el.text else ""
        items.append(
            Item(
                title=title,
                url=url,
                category=category,
                source=source,
                author=author,
                published=_child_text(entry, f"{ATOM}published", f"{ATOM}updated"),
                summary=_child_text(entry, f"{ATOM}summary", f"{ATOM}content")[:280],
            )
        )
    return items


def _atom_link(entry) -> str:
    """Prefer the normal web link (rel="alternate") over feed/self links."""
    fallback = ""
    for link in entry.findall(f"{ATOM}link"):
        href = (link.get("href") or "").strip()
        if not href:
            continue
        if link.get("rel") in (None, "alternate"):
            return href
        fallback = fallback or href
    return fallback


def fetch_items(url: str, category: str, source: str, limit: int = 5) -> list[Item]:
    """Fetch one feed and return at most `limit` items from it."""
    return parse_feed(fetch_feed(url), category, source)[:limit]
