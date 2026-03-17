"""
Monitor Israeli news RSS feeds for articles relevant to Bat Galim / Haifa area.
Tracks already-seen article GUIDs to avoid duplicate notifications.
"""

import feedparser
import logging
from datetime import datetime

from src.config import RSS_FEEDS, ALERT_KEYWORDS

logger = logging.getLogger(__name__)

_seen_guids: set[str] = set()


def _is_relevant(entry: dict) -> bool:
    """Return True if the RSS entry mentions any of the alert keywords."""
    text = " ".join([
        entry.get("title", ""),
        entry.get("summary", ""),
        entry.get("description", ""),
    ]).lower()
    return any(kw.lower() in text for kw in ALERT_KEYWORDS)


def _format_entry(source_name: str, entry: dict) -> str:
    """Format an RSS entry into a WhatsApp message."""
    title = entry.get("title", "(ללא כותרת)")
    link = entry.get("link", "")
    pub = entry.get("published", "")
    timestamp = datetime.now().strftime("%H:%M:%S")

    lines = [
        f"📰 *{source_name.upper()}* – עדכון חדשות",
        f"⏰ {timestamp}" + (f" | {pub}" if pub else ""),
        f"📌 {title}",
    ]
    if link:
        lines.append(f"🔗 {link}")
    return "\n".join(lines)


def fetch_news_alerts() -> list[str]:
    """
    Parse all configured RSS feeds and return formatted messages for new,
    relevant articles not yet seen.
    """
    messages = []
    for source_name, feed_url in RSS_FEEDS:
        try:
            feed = feedparser.parse(feed_url)
            for entry in feed.entries:
                guid = entry.get("id") or entry.get("link") or entry.get("title")
                if not guid or guid in _seen_guids:
                    continue
                if _is_relevant(entry):
                    _seen_guids.add(guid)
                    logger.info("Relevant news from %s: %s", source_name, entry.get("title"))
                    messages.append(_format_entry(source_name, entry))
        except Exception:
            logger.exception("Error parsing RSS feed: %s", feed_url)
    return messages
