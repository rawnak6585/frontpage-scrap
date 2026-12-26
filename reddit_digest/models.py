from dataclasses import dataclass


@dataclass(frozen=True)
class Post:
    """One Reddit post from a public feed."""

    title: str
    url: str
    subreddit: str
    author: str = ""
    published: str = ""
    summary: str = ""
