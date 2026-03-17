import os
from dotenv import load_dotenv

load_dotenv()

TWILIO_ACCOUNT_SID = os.environ["TWILIO_ACCOUNT_SID"]
TWILIO_AUTH_TOKEN = os.environ["TWILIO_AUTH_TOKEN"]
TWILIO_WHATSAPP_FROM = os.environ["TWILIO_WHATSAPP_FROM"]
RECIPIENT_WHATSAPP = os.environ["RECIPIENT_WHATSAPP"]

TELEGRAM_API_ID = int(os.environ["TELEGRAM_API_ID"])
TELEGRAM_API_HASH = os.environ["TELEGRAM_API_HASH"]
TELEGRAM_PHONE = os.environ["TELEGRAM_PHONE"]

POLL_INTERVAL_SECONDS = int(os.getenv("POLL_INTERVAL_SECONDS", "10"))
LOCATION = os.getenv("LOCATION", "בת גלים")

# Pikud HaOref
PIKUD_HAOREF_URL = "https://www.oref.org.il/WarningMessages/alert/alerts.json"
PIKUD_HAOREF_HEADERS = {
    "Referer": "https://www.oref.org.il/",
    "X-Requested-With": "XMLHttpRequest",
    "Accept": "application/json",
}

# RSS feeds - Israeli news
RSS_FEEDS = [
    ("ynet", "https://www.ynet.co.il/Integration/StoryRss1854.xml"),
    ("walla", "https://rss.walla.co.il/feed/1"),
    ("n12", "https://www.mako.co.il/rss/31750.xml"),
    ("kan", "https://www.kan.org.il/rss/news.xml"),
]

# Telegram public channels to monitor
TELEGRAM_CHANNELS = [
    "pikudHaoref",       # Official Pikud HaOref
    "tzevaadomisrael",   # Tzeva Adom alerts
    "news_israel_war",   # Israel war news
    "haifacity",         # Haifa city updates
]

# Keywords to filter (Bat Galim area)
ALERT_KEYWORDS = [
    "בת גלים",
    "חיפה",
    "הקריה",
    "צבע אדום",
    "ירי טילים",
    "כניסה למרחב מוגן",
    "אזעקה",
    "bat galim",
    "haifa",
]
