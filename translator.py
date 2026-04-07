"""
translator.py — Translate articles into Urdu, Hindi, English using Claude API
"""

import os
import json
import anthropic
import logging

log = logging.getLogger(__name__)

client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

SYSTEM_PROMPT = """You are a professional news journalist and translator.
Your job is to take a news article and write three short X (Twitter) posts
from it — one in Urdu, one in Hindi, and one in English.

Rules:
- Each post must be under 270 characters (leaving room for a URL)
- Each post must start with a relevant emoji
- End each post with 2–3 relevant hashtags
- Write in a neutral, journalistic tone
- Do NOT invent facts — only use what is given
- Urdu must be in proper Nastaliq script (not Roman Urdu)
- Hindi must be in Devanagari script

Return ONLY valid JSON in this exact format, nothing else:
{
  "urdu":   "...",
  "hindi":  "...",
  "english": "..."
}"""


def translate_article(article: dict) -> dict | None:
    """
    Send an article to Claude and get back 3 language versions for X.
    Returns dict with 'urdu', 'hindi', 'english' keys, or None on failure.
    """
    user_content = f"""Article Title: {article['title']}

Source: {article['source']}
Category: {article['category']}

Summary: {article['summary']}

Article URL: {article['url']}

Please write the three X posts now."""

    try:
        response = client.messages.create(
            model="claude-opus-4-5",
            max_tokens=600,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_content}]
        )

        raw = response.content[0].text.strip()

        # Strip markdown code fences if present
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        raw = raw.strip()

        result = json.loads(raw)

        # Append URL to each post
        url = article.get("url", "")
        if url:
            for lang in ["urdu", "hindi", "english"]:
                if lang in result:
                    post = result[lang].rstrip()
                    # Only append if there's room
                    if len(post) + len(url) + 1 <= 280:
                        result[lang] = post + "\n" + url

        return result

    except json.JSONDecodeError as e:
        log.error(f"JSON parse error from Claude response: {e}")
        log.debug(f"Raw response was: {raw}")
        return None
    except Exception as e:
        log.error(f"Claude API error: {e}")
        return None
