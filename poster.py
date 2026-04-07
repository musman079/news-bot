"""
poster.py — Post tweets to X (Twitter) using Tweepy v4 (API v2)
"""

import os
import logging
import tweepy

log = logging.getLogger(__name__)


def _get_client() -> tweepy.Client:
    """Create an authenticated Tweepy v2 client from environment variables."""
    return tweepy.Client(
        consumer_key=os.environ["X_API_KEY"],
        consumer_secret=os.environ["X_API_SECRET"],
        access_token=os.environ["X_ACCESS_TOKEN"],
        access_token_secret=os.environ["X_ACCESS_SECRET"],
        wait_on_rate_limit=True,
    )


def post_to_twitter(text: str, lang: str = "unknown") -> bool:
    """
    Post a single tweet. Returns True on success, False on failure.

    Args:
        text: The tweet text (must be ≤280 chars)
        lang: Language label for logging only
    """
    # Safety check — never post empty or oversized tweets
    if not text or not text.strip():
        log.warning(f"[{lang}] Empty tweet text, skipping.")
        return False

    if len(text) > 280:
        log.warning(f"[{lang}] Tweet too long ({len(text)} chars), truncating.")
        text = text[:277] + "..."

    try:
        client = _get_client()
        response = client.create_tweet(text=text)

        if response.data and response.data.get("id"):
            tweet_id = response.data["id"]
            log.info(f"[{lang}] Tweet posted: https://x.com/i/web/status/{tweet_id}")
            return True
        else:
            log.error(f"[{lang}] Unexpected response: {response}")
            return False

    except tweepy.TweepyException as e:
        # Handle common X API errors gracefully
        error_msg = str(e)
        if "duplicate" in error_msg.lower():
            log.warning(f"[{lang}] Duplicate tweet detected, skipping.")
        elif "rate limit" in error_msg.lower():
            log.error(f"[{lang}] Rate limit hit: {e}")
        else:
            log.error(f"[{lang}] Tweepy error: {e}")
        return False

    except Exception as e:
        log.error(f"[{lang}] Unexpected error posting tweet: {e}")
        return False
