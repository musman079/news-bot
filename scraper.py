"""
scraper.py — Fetch latest news from RSS feeds
"""

import feedparser
import logging
from datetime import datetime, timezone

log = logging.getLogger(__name__)

# ── RSS Feed Sources ───────────────────────────────────────────────────────────
# Add or remove feeds here as you like
RSS_FEEDS = [
    {"name": "Dawn",        "url": "https://www.dawn.com/feeds/home",                     "category": "Pakistan"},
    {"name": "Geo News",    "url": "https://www.geo.tv/rss/1",                            "category": "Pakistan"},
    {"name": "BBC Urdu",    "url": "https://feeds.bbci.co.uk/urdu/rss.xml",               "category": "International"},
    {"name": "ARY News",    "url": "https://arynews.tv/feed/",                            "category": "Pakistan"},
    {"name": "Reuters",     "url": "https://feeds.reuters.com/reuters/topNews",           "category": "International"},
    {"name": "Al Jazeera",  "url": "https://www.aljazeera.com/xml/rss/all.xml",           "category": "International"},
    {"name": "The News",    "url": "https://www.thenews.com.pk/rss/1/1",                  "category": "Pakistan"},
]


def fetch_news(limit: int = 20) -> list[dict]:
    """
    Fetch latest articles from all RSS feeds.
    Returns a list of article dicts, sorted by newest first.
    """
    all_articles = []

    for feed_info in RSS_FEEDS:
        try:
            log.info(f"Fetching: {feed_info['name']}...")
            feed = feedparser.parse(feed_info["url"])

            for entry in feed.entries[:5]:   # Max 5 per source
                # Extract publish date (fallback to now if missing)
                published = None
                if hasattr(entry, "published_parsed") and entry.published_parsed:
                    published = datetime(*entry.published_parsed[:6], tzinfo=timezone.utc)
                else:
                    published = datetime.now(timezone.utc)

                # Extract clean summary (strip HTML tags simply)
                summary = getattr(entry, "summary", "") or ""
                summary = _strip_html(summary)[:500]   # Limit length

                article = {
                    "title":     getattr(entry, "title", "").strip(),
                    "summary":   summary,
                    "url":       getattr(entry, "link", ""),
                    "source":    feed_info["name"],
                    "category":  feed_info["category"],
                    "published": published.isoformat(),
                }

                # Skip articles with empty titles
                if article["title"]:
                    all_articles.append(article)

        except Exception as e:
            log.error(f"Failed to fetch {feed_info['name']}: {e}")
            continue

    # Sort by newest first
    all_articles.sort(key=lambda x: x["published"], reverse=True)

    log.info(f"Total articles fetched: {len(all_articles)}")
    return all_articles[:limit]


def _strip_html(text: str) -> str:
    """Very basic HTML tag remover (no external deps needed)."""
    import re
    clean = re.sub(r"<[^>]+>", "", text)
    clean = clean.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
    return clean.strip()
