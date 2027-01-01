"""Load a JSON config file so users can define their own page.

A config file is a small text file that remembers your choices, so you
do not have to type them on every run. Anything typed on the command
line overrides the file. Example (see examples/config.example.json):

    {
      "categories": {
        "Tech": [{"name": "Hacker News", "url": "https://news.ycombinator.com/rss"}],
        "My Picks": ["https://example.com/feed.xml"]
      },
      "keywords": ["python"],
      "exclude": ["crypto"],
      "limit_per_feed": 3,
      "max_total": 20,
      "sort": "newest"
    }

``categories`` may also be a simple list of built-in category names,
for example ``["tech", "youtube"]``.
"""

import json
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlparse

from .models import Source


class ConfigError(Exception):
    """Raised when a config file is missing or not shaped as expected."""


@dataclass
class Config:
    """Settings read from a config file; None/empty means "not set"."""

    preset_categories: list[str] = field(default_factory=list)
    custom_categories: dict[str, list[Source]] = field(default_factory=dict)
    feeds: list[str] = field(default_factory=list)
    keywords: list[str] = field(default_factory=list)
    exclude: list[str] = field(default_factory=list)
    limit_per_feed: int | None = None
    since: str | None = None
    max_total: int | None = None
    sort: str | None = None
    format: str | None = None
    db: str | None = None


def _string_list(value, key: str) -> list[str]:
    if value is None:
        return []
    if not isinstance(value, list) or not all(isinstance(v, str) for v in value):
        raise ConfigError(f"Config key {key!r} must be a list of strings.")
    return list(value)


def _optional_int(data: dict, *keys: str) -> int | None:
    for key in keys:
        if data.get(key) is not None:
            value = data[key]
            if not isinstance(value, int) or isinstance(value, bool):
                raise ConfigError(f"Config key {key!r} must be a whole number.")
            return value
    return None


def _parse_source(entry, category: str) -> Source:
    """One source is either a URL string or {"name": ..., "url": ...}."""
    if isinstance(entry, str):
        return Source(urlparse(entry).netloc or entry, entry)
    if isinstance(entry, dict) and isinstance(entry.get("url"), str):
        name = entry.get("name") or urlparse(entry["url"]).netloc or entry["url"]
        return Source(str(name), entry["url"])
    raise ConfigError(
        f"Sources in category {category!r} must be feed URLs or "
        '{"name": ..., "url": ...} objects.'
    )


def parse_config(data) -> Config:
    """Turn already-loaded JSON data into a Config, checking its shape."""
    if not isinstance(data, dict):
        raise ConfigError("Config file must contain a JSON object { ... }.")

    config = Config()
    categories = data.get("categories")
    if isinstance(categories, list):
        config.preset_categories = _string_list(categories, "categories")
    elif isinstance(categories, dict):
        for name, entries in categories.items():
            if not isinstance(entries, list):
                raise ConfigError(f"Category {name!r} must be a list of sources.")
            config.custom_categories[str(name)] = [
                _parse_source(entry, str(name)) for entry in entries
            ]
    elif categories is not None:
        raise ConfigError(
            "Config key 'categories' must be a list of built-in names "
            "or an object mapping your category names to sources."
        )

    config.feeds = _string_list(data.get("feeds", data.get("custom_feeds")), "feeds")
    config.keywords = _string_list(data.get("keywords", data.get("include")), "keywords")
    config.exclude = _string_list(data.get("exclude"), "exclude")
    config.limit_per_feed = _optional_int(
        data, "limit_per_feed", "limit_per_source", "limit"
    )
    config.max_total = _optional_int(data, "max_total")
    for key in ("since", "sort", "format", "db"):
        value = data.get(key)
        if value is not None and not isinstance(value, str):
            raise ConfigError(f"Config key {key!r} must be a string.")
        setattr(config, key, value)
    if config.sort is not None and config.sort not in ("newest", "oldest"):
        raise ConfigError("Config key 'sort' must be \"newest\" or \"oldest\".")
    if config.format is not None and config.format not in ("markdown", "json", "html"):
        raise ConfigError("Config key 'format' must be \"markdown\", \"json\" or \"html\".")
    return config


def load_config(path: str | Path) -> Config:
    """Read and parse a JSON config file, with friendly errors."""
    try:
        text = Path(path).read_text(encoding="utf-8")
    except OSError as error:
        raise ConfigError(f"Could not read config file {path}: {error}") from error
    try:
        data = json.loads(text)
    except json.JSONDecodeError as error:
        raise ConfigError(f"Config file {path} is not valid JSON: {error}") from error
    return parse_config(data)
