"""
PLM – Personal Location Monitor for Bat Galim residents.

Monitors:
  1. Pikud HaOref (Home Front Command) API – real-time rocket/missile alerts
  2. Israeli news RSS feeds – filtered by location keywords
  3. Telegram public channels – live channel messages

Delivers alerts via WhatsApp (Twilio).
"""

import asyncio
import logging
import signal
import sys
import time

from src.pikud_haoref import fetch_active_alerts
from src.news_monitor import fetch_news_alerts
from src.telegram_monitor import (
    start_telegram_client,
    collect_telegram_alerts,
    stop_telegram_client,
)
from src.notifier import send_alerts
from src.config import POLL_INTERVAL_SECONDS, LOCATION

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)

_running = True


def _handle_shutdown(sig, frame):
    global _running
    logger.info("Shutdown signal received, stopping...")
    _running = False


async def main_loop():
    signal.signal(signal.SIGINT, _handle_shutdown)
    signal.signal(signal.SIGTERM, _handle_shutdown)

    logger.info("Starting PLM – monitoring alerts for: %s", LOCATION)

    # Start Telegram client (async, stays connected in background)
    await start_telegram_client()

    try:
        while _running:
            alerts: list[str] = []

            # 1. Pikud HaOref (synchronous HTTP poll)
            alerts += fetch_active_alerts()

            # 2. News RSS feeds
            alerts += fetch_news_alerts()

            # 3. Telegram channels (collect buffered messages)
            alerts += collect_telegram_alerts()

            if alerts:
                logger.info("Sending %d alert(s)", len(alerts))
                send_alerts(alerts)
            else:
                logger.debug("No new alerts")

            # Run Telegram event loop briefly to process incoming messages
            await asyncio.sleep(POLL_INTERVAL_SECONDS)

    finally:
        await stop_telegram_client()
        logger.info("PLM stopped.")


if __name__ == "__main__":
    asyncio.run(main_loop())
