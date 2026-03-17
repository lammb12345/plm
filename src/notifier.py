"""
Send WhatsApp notifications via Twilio.
"""

import logging
from twilio.rest import Client

from src.config import (
    TWILIO_ACCOUNT_SID,
    TWILIO_AUTH_TOKEN,
    TWILIO_WHATSAPP_FROM,
    RECIPIENT_WHATSAPP,
)

logger = logging.getLogger(__name__)

_twilio_client: Client | None = None


def _get_client() -> Client:
    global _twilio_client
    if _twilio_client is None:
        _twilio_client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
    return _twilio_client


def send_whatsapp(message: str) -> bool:
    """
    Send a WhatsApp message to the configured recipient.
    Returns True on success, False on failure.
    """
    try:
        client = _get_client()
        msg = client.messages.create(
            from_=TWILIO_WHATSAPP_FROM,
            to=RECIPIENT_WHATSAPP,
            body=message,
        )
        logger.info("WhatsApp sent: sid=%s", msg.sid)
        return True
    except Exception:
        logger.exception("Failed to send WhatsApp message")
        return False


def send_alerts(messages: list[str]) -> None:
    """Send a batch of alert messages, one WhatsApp per alert."""
    for msg in messages:
        send_whatsapp(msg)
