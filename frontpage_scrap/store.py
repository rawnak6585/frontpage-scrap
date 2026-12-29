"""Remember seen item URLs in a local SQLite database."""

import sqlite3
from collections.abc import Iterable
from datetime import datetime, timezone
from pathlib import Path

from .models import Item

DEFAULT_DB_PATH = Path("seen.db")


class SeenStore:
    """Persistent set of seen item URLs backed by SQLite."""

    def __init__(self, path: str | Path = DEFAULT_DB_PATH) -> None:
        self.path = Path(path)
        if self.path.parent and str(self.path.parent) not in ("", "."):
            self.path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(self.path)
        self._conn.execute(
            """
            CREATE TABLE IF NOT EXISTS seen_items (
                url TEXT PRIMARY KEY,
                first_seen_at TEXT NOT NULL
            )
            """
        )
        self._conn.commit()

    def close(self) -> None:
        self._conn.close()

    def __enter__(self) -> "SeenStore":
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.close()

    def seen_urls(self, urls: Iterable[str]) -> set[str]:
        """Return the subset of ``urls`` already recorded in the database."""
        unique = [u for u in dict.fromkeys(urls) if u]
        if not unique:
            return set()
        found: set[str] = set()
        # Query in chunks to stay well below SQLite's bind-parameter limit.
        chunk_size = 500
        for start in range(0, len(unique), chunk_size):
            chunk = unique[start : start + chunk_size]
            placeholders = ",".join("?" for _ in chunk)
            rows = self._conn.execute(
                f"SELECT url FROM seen_items WHERE url IN ({placeholders})",
                chunk,
            ).fetchall()
            found.update(row[0] for row in rows)
        return found

    def filter_unseen(self, items: list[Item]) -> list[Item]:
        """Return only items whose URL has not been seen before."""
        if not items:
            return []
        already_seen = self.seen_urls(item.url for item in items)
        return [item for item in items if item.url not in already_seen]

    def mark_seen(self, items: Iterable[Item]) -> int:
        """Record item URLs as seen and return how many new rows were added."""
        urls = [item.url for item in items if item.url]
        if not urls:
            return 0
        now = datetime.now(timezone.utc).isoformat()
        before = self._conn.total_changes
        self._conn.executemany(
            "INSERT OR IGNORE INTO seen_items (url, first_seen_at) VALUES (?, ?)",
            [(url, now) for url in dict.fromkeys(urls)],
        )
        self._conn.commit()
        return self._conn.total_changes - before
