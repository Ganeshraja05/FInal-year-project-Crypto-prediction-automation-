import logging
import requests
from config import CONFIG

logger = logging.getLogger(__name__)


def send_telegram_alert(message):
    token = CONFIG.get("telegram", {}).get("bot_token")
    chat_id = CONFIG.get("telegram", {}).get("chat_id")

    if not token or not chat_id:
        logger.error("Telegram token or chat_id missing in CONFIG")
        return False

    url = f"https://api.telegram.org/bot{token}/sendMessage"

    payload = {
        "chat_id": chat_id,
        "text": message
    }

    try:
        resp = requests.post(url, data=payload, timeout=10)
        try:
            data = resp.json()
        except ValueError:
            data = None

        if not resp.ok or (isinstance(data, dict) and not data.get("ok", False)):
            logger.error("Telegram API error: status=%s response=%s", resp.status_code, data or resp.text)
            return False

        return True
    except requests.RequestException as e:
        logger.error("Failed to send Telegram message: %s", e)
        return False
