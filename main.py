"""
News Automation Bot - Main Entry Point
Scrapes RSS feeds, translates via Claude API, posts to X (Twitter)
"""

import os
import json
import time
import hashlib
import logging
from datetime import datetime
from scraper import fetch_news
from translator import translate_article
from poster import post_to_twitter

# ── Logging setup ──────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler()]
)
log = logging.getLogger(__name__)

# ── Config ─────────────────────────────────────────────────────────────────────
POSTS_PER_RUN   = 5          # How many news items to process per run
DELAY_BETWEEN   = 30         # Seconds between X posts (avoid rate limits)
POSTED_LOG      = "posted_hashes.json"   # Tracks already-posted articles
LANGUAGES       = ["urdu", "hindi", "english"]


def load_posted() -> set:
    """Load previously posted article hashes to avoid duplicates."""
    if os.path.exists(POSTED_LOG):
        with open(POSTED_LOG, "r") as f:
            data = json.load(f)
            return set(data.get("hashes", []))
    return set()


def save_posted(hashes: set):
    """Save posted hashes. Keep only last 500 to avoid file bloat."""
    recent = list(hashes)[-500:]
    with open(POSTED_LOG, "w") as f:
        json.dump({"hashes": recent, "updated": datetime.utcnow().isoformat()}, f, indent=2)


def article_hash(title: str) -> str:
    """Create a short hash of the article title to track duplicates."""
    return hashlib.md5(title.lower().strip().encode()).hexdigest()[:12]


def run():
    log.info("=" * 60)
    log.info(f"News Bot started at {datetime.utcnow().isoformat()} UTC")
    log.info("=" * 60)

    # 1. Load duplicate-prevention log
    posted_hashes = load_posted()
    log.info(f"Loaded {len(posted_hashes)} previously posted hashes")

    # 2. Fetch fresh news from RSS feeds
    log.info("Fetching news from RSS feeds...")
    articles = fetch_news(limit=20)   # fetch more than needed, filter later
    log.info(f"Found {len(articles)} total articles")

    # 3. Filter out already-posted articles
    new_articles = []
    for article in articles:
        h = article_hash(article["title"])
        if h not in posted_hashes:
            new_articles.append((h, article))

    log.info(f"{len(new_articles)} new articles after dedup filter")

    if not new_articles:
        log.info("No new articles to post. Exiting.")
        return

    # 4. Process up to POSTS_PER_RUN articles
    processed = 0
    for h, article in new_articles[:POSTS_PER_RUN]:
        log.info(f"\n── Processing: {article['title'][:60]}...")

        try:
            # 5. Translate into all three languages
            translated = translate_article(article)

            if not translated:
                log.warning("Translation failed, skipping article.")
                continue

            # 6. Post each language version to X
            for lang in LANGUAGES:
                text = translated.get(lang)
                if not text:
                    log.warning(f"No {lang} translation found, skipping.")
                    continue

                log.info(f"Posting [{lang.upper()}]: {text[:60]}...")
                success = post_to_twitter(text, lang=lang)

                if success:
                    log.info(f"  ✓ Posted {lang} version successfully")
                else:
                    log.warning(f"  ✗ Failed to post {lang} version")

                time.sleep(DELAY_BETWEEN)   # Space out posts

            # 7. Mark article as posted
            posted_hashes.add(h)
            processed += 1

        except Exception as e:
            log.error(f"Error processing article '{article['title']}': {e}")
            continue

    # 8. Save updated hash log
    save_posted(posted_hashes)
    log.info(f"\nDone! Processed {processed} articles.")
    log.info("=" * 60)


if __name__ == "__main__":
    run()
