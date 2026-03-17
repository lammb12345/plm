"""
Monitor Pikud HaOref (Home Front Command) real-time alerts API.
Polls every POLL_INTERVAL_SECONDS for active alerts in the configured location.
"""

import requests
import logging
from datetime import datetime

from src.config import (
    PIKUD_HAOREF_URL,
    PIKUD_HAOREF_HEADERS,
    LOCATION,
    ALERT_KEYWORDS,
)

logger = logging.getLogger(__name__)

_last_alert_id = None


def _is_relevant(alert_data: dict) -> bool:
    """Return True if the alert concerns our location."""
    cities = alert_data.get("data", [])
    for city in cities:
        if any(kw in city for kw in [LOCATION, "חיפה", "בת גלים"]):
            return True
    return False


def _format_alert(alert_data: dict) -> str:
    """Format a Pikud HaOref alert into a WhatsApp message."""
    title = alert_data.get("title", "התרעה")
    desc = alert_data.get("desc", "")
    cities = ", ".join(alert_data.get("data", []))
    timestamp = datetime.now().strftime("%H:%M:%S")

    lines = [
        f"🚨 *{title}*",
        f"⏰ {timestamp}",
        f"📍 אזורים: {cities}",
    ]
    if desc:
        lines.append(f"ℹ️ {desc}")
    lines.append("\nמקור: פיקוד העורף")
    return "\n".join(lines)


def fetch_active_alerts() -> list[str]:
    """
    Poll the Pikud HaOref API and return a list of formatted alert messages
    relevant to the configured location.
    Returns an empty list if no relevant alerts are active.
    """
    global _last_alert_id
    try:
        response = requests.get(
            PIKUD_HAOREF_URL,
            headers=PIKUD_HAOREF_HEADERS,
            timeout=5,
        )
        # API returns empty body or 204 when no active alerts
        if response.status_code == 204 or not response.text.strip():
            return []

        data = response.json()
        if not data:
            return []

        alert_id = data.get("id")
        # Avoid sending the same alert twice
        if alert_id and alert_id == _last_alert_id:
            return []

        if not _is_relevant(data):
            return []

        _last_alert_id = alert_id
        logger.info("New Pikud HaOref alert: id=%s cities=%s", alert_id, data.get("data"))
        return [_format_alert(data)]

    except requests.exceptions.Timeout:
        logger.warning("Pikud HaOref API timed out")
    except requests.exceptions.ConnectionError:
        logger.warning("Pikud HaOref API connection error")
    except Exception:
        logger.exception("Unexpected error fetching Pikud HaOref alerts")
    return []
