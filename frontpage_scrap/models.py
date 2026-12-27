"""Small data types shared by the whole project."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Source:
    """One feed we can read: a friendly name plus its feed URL."""

    name: str
    url: str


@dataclass(frozen=True)
class Item:
    """One story, post, or video from a feed."""

    title: str
    url: str
    category: str  # display name, e.g. "Tech"
    source: str  # display name, e.g. "Hacker News"
    author: str = ""
    published: str = ""
    summary: str = ""
