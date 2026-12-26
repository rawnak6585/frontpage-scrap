import pytest

from reddit_digest.cli import SAMPLE_FEED
from reddit_digest.feed import feed_url, parse_feed, validate_subreddit


def test_validate_subreddit_accepts_prefix():
    assert validate_subreddit("r/python") == "python"


@pytest.mark.parametrize("bad", ["", "a", "has space", "../etc", "r/"])
def test_validate_subreddit_rejects_bad_names(bad):
    with pytest.raises(ValueError):
        validate_subreddit(bad)


def test_feed_url():
    assert feed_url("opensource") == "https://www.reddit.com/r/opensource/.rss"


def test_parse_sample_feed():
    posts = parse_feed(SAMPLE_FEED, "python")
    assert len(posts) == 2
    assert posts[0].author == "example_dev"
    assert posts[0].subreddit == "python"
    assert posts[0].url.startswith("https://www.reddit.com/")
