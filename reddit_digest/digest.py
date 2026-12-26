"""Filter, deduplicate and render posts as a Markdown digest."""

from datetime import date

from .models import Post


def filter_keywords(posts: list[Post], keywords: list[str]) -> list[Post]:
    """Keep posts whose title or summary contains any keyword (case-insensitive).

    An empty keyword list keeps everything.
    """
    if not keywords:
        return list(posts)
    needles = [k.lower() for k in keywords if k.strip()]
    return [
        post
        for post in posts
        if any(n in post.title.lower() or n in post.summary.lower() for n in needles)
    ]


def dedupe(posts: list[Post]) -> list[Post]:
    """Drop duplicate URLs, keeping the first occurrence and original order."""
    seen: set[str] = set()
    unique: list[Post] = []
    for post in posts:
        if post.url not in seen:
            seen.add(post.url)
            unique.append(post)
    return unique


def render_markdown(posts: list[Post], title: str = "Reddit Digest", today: date | None = None) -> str:
    """Render posts grouped by subreddit as Markdown."""
    today = today or date.today()
    lines = [f"# {title} — {today.isoformat()}", ""]
    if not posts:
        lines.append("No posts matched today. Try different subreddits or keywords.")
        lines.append("")
        return "\n".join(lines)

    by_subreddit: dict[str, list[Post]] = {}
    for post in posts:
        by_subreddit.setdefault(post.subreddit, []).append(post)

    for subreddit in sorted(by_subreddit):
        lines.append(f"## r/{subreddit}")
        lines.append("")
        for post in by_subreddit[subreddit]:
            author = f" by u/{post.author}" if post.author else ""
            lines.append(f"- [{post.title}]({post.url}){author}")
        lines.append("")
    return "\n".join(lines)
