import io
import urllib.error
from email.message import Message

import pytest

from frontpage_scrap.feed import FeedError, fetch_feed, parse_feed

RSS = """<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:dc="http://purl.org/dc/elements/1.1/">
  <channel>
    <title>Example News</title>
    <item>
      <title>First story</title>
      <link>https://example.com/1</link>
      <description>A &lt;b&gt;bold&lt;/b&gt; summary</description>
      <dc:creator>Ann</dc:creator>
      <pubDate>Sun, 27 Dec 2026 10:00:00 GMT</pubDate>
    </item>
    <item>
      <title>Missing its link, should be skipped</title>
    </item>
    <item>
      <title>Second story</title>
      <link>https://example.com/2</link>
    </item>
  </channel>
</rss>
"""

ATOM = """<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
  <entry>
    <title>New video</title>
    <link rel="self" href="https://example.com/feed.xml"/>
    <link rel="alternate" href="https://example.com/watch?v=1"/>
    <author><name>Some Channel</name></author>
    <published>2026-12-27T10:00:00+00:00</published>
    <summary>About this video</summary>
  </entry>
</feed>
"""

HTML_PAGE = "<!DOCTYPE html><html><body>Please verify you are human</body></html>"


def test_parse_rss():
    items = parse_feed(RSS, "Tech", "Example News")
    assert [i.title for i in items] == ["First story", "Second story"]
    assert items[0].url == "https://example.com/1"
    assert items[0].author == "Ann"
    assert items[0].summary == "A bold summary"
    assert items[0].category == "Tech"
    assert items[0].source == "Example News"


def test_parse_atom_prefers_alternate_link():
    items = parse_feed(ATOM, "YouTube", "Some Channel")
    assert len(items) == 1
    assert items[0].url == "https://example.com/watch?v=1"
    assert items[0].author == "Some Channel"


def test_parse_rejects_garbage():
    with pytest.raises(FeedError):
        parse_feed("this is not xml", "Tech", "Broken")
    with pytest.raises(FeedError):
        parse_feed("<somethingelse/>", "Tech", "Broken")


class FakeResponse(io.BytesIO):
    def __init__(self, body: str, content_type: str):
        super().__init__(body.encode("utf-8"))
        self.headers = Message()
        self.headers["Content-Type"] = content_type

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def test_fetch_feed_accepts_xml():
    opener = lambda request, timeout: FakeResponse(RSS, "application/rss+xml")
    assert "First story" in fetch_feed("https://example.com/feed", opener=opener)


def test_fetch_feed_rejects_html_challenge_page():
    opener = lambda request, timeout: FakeResponse(HTML_PAGE, "text/html")
    with pytest.raises(FeedError, match="did not return a feed"):
        fetch_feed("https://example.com/feed", opener=opener)


def test_fetch_feed_retries_once_on_429_honoring_retry_after():
    calls = []
    waits = []

    def opener(request, timeout):
        calls.append(1)
        if len(calls) == 1:
            headers = Message()
            headers["Retry-After"] = "3"
            raise urllib.error.HTTPError(request.full_url, 429, "slow down", headers, None)
        return FakeResponse(RSS, "application/rss+xml")

    body = fetch_feed("https://example.com/feed", opener=opener, sleep=waits.append)
    assert "First story" in body
    assert len(calls) == 2
    assert waits == [3.0]


def test_fetch_feed_does_not_retry_404():
    calls = []

    def opener(request, timeout):
        calls.append(1)
        raise urllib.error.HTTPError(request.full_url, 404, "gone", Message(), None)

    with pytest.raises(FeedError, match="HTTP 404"):
        fetch_feed("https://example.com/feed", opener=opener, sleep=lambda s: None)
    assert len(calls) == 1
