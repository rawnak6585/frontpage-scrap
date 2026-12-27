"""Built-in category presets.

Every source here publishes an open RSS or Atom feed, so no API key or
account is needed. To add a source, find its feed URL and add one line.
"""

from .models import Source

# Keys are lowercase so `--category TECH` and `--category tech` both work.
# Each value is (display name, list of sources).
CATEGORIES: dict[str, tuple[str, list[Source]]] = {
    "tech": (
        "Tech",
        [
            Source("Hacker News", "https://news.ycombinator.com/rss"),
            Source("Ars Technica", "https://feeds.arstechnica.com/arstechnica/index"),
            Source("The Verge", "https://www.theverge.com/rss/index.xml"),
        ],
    ),
    "politics": (
        "Politics",
        [
            Source("BBC Politics", "https://feeds.bbci.co.uk/news/politics/rss.xml"),
            Source("NPR Politics", "https://feeds.npr.org/1014/rss.xml"),
            Source("The Guardian Politics", "https://www.theguardian.com/politics/rss"),
        ],
    ),
    "memes": (
        "Memes",
        [
            Source("Memes (lemmy.world)", "https://lemmy.world/feeds/c/memes.xml?sort=Active"),
            Source("Memes (lemmy.ml)", "https://lemmy.ml/feeds/c/memes.xml?sort=Active"),
            Source(
                "Programmer Humor (lemmy.world)",
                "https://lemmy.world/feeds/c/ProgrammerHumor.xml?sort=Active",
            ),
        ],
    ),
    "youtube": (
        "YouTube",
        [
            # Every YouTube channel publishes a feed of its newest videos.
            Source(
                "Veritasium",
                "https://www.youtube.com/feeds/videos.xml?channel_id=UCHnyfMqiRRG1u-2MsSQLbXA",
            ),
            Source(
                "Marques Brownlee",
                "https://www.youtube.com/feeds/videos.xml?channel_id=UCBJycsmduvYEL83R_U4JriQ",
            ),
            Source(
                "Kurzgesagt",
                "https://www.youtube.com/feeds/videos.xml?channel_id=UCsXVk37bltHxD1rDPwtNM8Q",
            ),
        ],
    ),
}


def get_category(name: str) -> tuple[str, list[Source]]:
    """Look up a category by name (case-insensitive) or raise ValueError."""
    key = name.strip().lower()
    if key not in CATEGORIES:
        known = ", ".join(sorted(CATEGORIES))
        raise ValueError(f"Unknown category {name!r}. Known categories: {known}")
    return CATEGORIES[key]


def list_categories() -> str:
    """A friendly list of categories and their sources, for --list-categories."""
    lines = ["Available categories:", ""]
    for key in CATEGORIES:
        display, sources = CATEGORIES[key]
        lines.append(f"{key} ({display}):")
        for source in sources:
            lines.append(f"  - {source.name}")
        lines.append("")
    return "\n".join(lines).rstrip()
