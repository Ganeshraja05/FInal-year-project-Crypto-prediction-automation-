import logging
import requests
import pandas as pd
from config import CONFIG

# ❌ Hard-coded API key (NOT recommended for production)
COINGECKO_API_KEY = "CG-wuWZMu17GdmP7H9yUUzamzTY"

logger = logging.getLogger(__name__)


def fetch_crypto_data(coin_id: str) -> pd.DataFrame:
    url = f"{CONFIG['coingecko']['base_url']}/coins/{coin_id}/ohlc"

    headers = {
        "x-cg-pro-api-key": COINGECKO_API_KEY
    }

    params = {
        "vs_currency": CONFIG["coingecko"]["vs_currency"],
        "days": CONFIG["coingecko"]["days"]
    }

    logger.info("Fetching OHLC for %s from %s", coin_id, url)

    try:
        response = requests.get(url, headers=headers, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
    except Exception as e:
        logger.error("Failed to fetch data for %s: %s", coin_id, e)
        raise

    df = pd.DataFrame(
        data,
        columns=["timestamp", "open", "high", "low", "close"]
    )

    df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms")
    df.set_index("timestamp", inplace=True)

    logger.info("Fetched %s rows for %s", len(df), coin_id)

    return df
