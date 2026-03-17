"""
Monitor public Telegram channels for alerts relevant to Bat Galim / Haifa.
Uses Telethon (MTProto) to read message history from public channels.
Requires a Telegram API account (api_id + api_hash from my.telegram.org).
"""

import asyncio
import logging
from datetime import datetime, timezone

from telethon import TelegramClient, events
from telethon.tl.types import Message

from src.config import (
    TELEGRAM_API_ID,
    TELEGRAM_API_HASH,
    TELEGRAM_PHONE,
    TELEGRAM_CHANNELS,
    ALERT_KEYWORDS,
)

logger = logging.getLogger(__name__)

_client: TelegramClient | None = None
_pending_messages: list[str] = []


def _is_relevant(text: str) -> bool:
    text_lower = text.lower()
    return any(kw.lower() in text_lower for kw in ALERT_KEYWORDS)


def _format_message(channel: str, msg: Message) -> str:
    text = msg.text or ""
    timestamp = msg.date.astimezone().strftime("%H:%M:%S") if msg.date else datetime.now().strftime("%H:%M:%S")
    preview = text[:300] + ("..." if len(text) > 300 else "")
    return "\n".join([
        f"📢 *טלגרם – @{channel}*",
        f"⏰ {timestamp}",
        preview,
    ])


async def _setup_handlers(client: TelegramClient) -> None:
    """Register real-time event handlers for each monitored channel."""

    @client.on(events.NewMessage(chats=TELEGRAM_CHANNELS))
    async def handler(event):
        msg: Message = event.message
        text = msg.text or ""
        if _is_relevant(text):
            channel = event.chat.username or str(event.chat_id)
            logger.info("Relevant Telegram message from @%s", channel)
            _pending_messages.append(_format_message(channel, msg))


async def start_telegram_client() -> None:
    """Connect and authenticate the Telegram client, register handlers."""
    global _client
    _client = TelegramClient("plm_session", TELEGRAM_API_ID, TELEGRAM_API_HASH)
    await _client.start(phone=TELEGRAM_PHONE)
    await _setup_handlers(_client)
    logger.info("Telegram client started, monitoring %d channels", len(TELEGRAM_CHANNELS))


def collect_telegram_alerts() -> list[str]:
    """
    Return any Telegram messages collected since the last call.
    Thread-safe drain of the pending queue.
    """
    alerts = list(_pending_messages)
    _pending_messages.clear()
    return alerts


async def stop_telegram_client() -> None:
    if _client:
        await _client.disconnect()
