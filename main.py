import json
import csv
import os
import time
from datetime import datetime
from telegram_alert import send_telegram_alert
import sys
import logging
from ensemble import ensemble_decision
from gemini_reasoning import explain_signal
from accuracy_tracker import update_accuracy, accuracy_percentage

if os.name == "nt":
    import ctypes
    import msvcrt
    from ctypes import wintypes

from data_fetcher import fetch_crypto_data
from indicators import calculate_indicators
from predictor import predict_price
from data_storage import init_db
from config import CONFIG

OUTPUT_FILE = os.path.join(os.path.dirname(__file__), "predictions.csv")


def run():
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)

    init_db()
    results = []

    for coin in CONFIG["coingecko"]["coins"]:
        df = calculate_indicators(fetch_crypto_data(coin))
        signal, confidence, price = predict_price(df)

        record = {
            "time": datetime.now().isoformat(),
            "coin": coin,
            "signal": signal,
            "confidence": confidence,
            "price": price
        }

        # Always store result
        results.append(record)

        # Compute ensemble and AI explanation using latest indicators
        try:
            last_row = df.iloc[-1]
            sma_20 = last_row.get("sma_20")
            upper_band = last_row.get("bb_upper")
            lower_band = last_row.get("bb_lower")

            # we only have one model here; pass same signal to ensemble to keep API
            final_signal = ensemble_decision(signal, signal, signal)

            # call AI explanation if indicators exist
            if price is not None and sma_20 is not None and upper_band is not None and lower_band is not None:
                try:
                    explanation = explain_signal(final_signal, price, sma_20, upper_band, lower_band)
                    print("AI Reasoning:", explanation)
                except Exception:
                    logger.exception("Failed to generate AI explanation for %s", coin)
        except Exception:
            logger.exception("Error preparing explanation for %s", coin)

        # Send Telegram alert for configured signals (defaults include HOLD)
        alert_signals = CONFIG.get("prediction", {}).get("alert_signals", ["BUY", "SELL", "HOLD"])
        threshold = CONFIG["prediction"]["confidence_threshold"]

        if signal in alert_signals and confidence >= threshold:
            msg = (
                f"📊 Crypto Alert\n"
                f"Coin: {coin}\n"
                f"Signal: {signal}\n"
                f"Confidence: {confidence}\n"
                f"Price: {price}"
            )
            sent = send_telegram_alert(msg)
            if not sent:
                retries = CONFIG.get("telegram", {}).get("retries", 3)
                delay = CONFIG.get("telegram", {}).get("delay_secs", 2)
                for attempt in range(1, retries + 1):
                    logger.info("Retrying Telegram send %s/%s for %s", attempt, retries, coin)
                    time.sleep(delay)
                    if send_telegram_alert(msg):
                        sent = True
                        break

            if sent:
                logger.info("Telegram alert sent for %s: %s", coin, signal)
            else:
                logger.error("Failed to send Telegram alert for %s after retries", coin)

    write_to_csv(results)
    

def write_to_csv(data):
    file_exists = os.path.isfile(OUTPUT_FILE)

    # Retry parameters (can be added to config.json under "write_retry")
    attempts = CONFIG.get("write_retry", {}).get("attempts", 10)
    delay = CONFIG.get("write_retry", {}).get("delay_secs", 1)

    for attempt in range(1, attempts + 1):
        try:
            with open(OUTPUT_FILE, mode="a", newline="") as file:
                writer = csv.DictWriter(
                    file,
                    fieldnames=["time", "coin", "signal", "confidence", "price"]
                )

                if not file_exists:
                    writer.writeheader()

                for row in data:
                    writer.writerow(row)

            # success
            return
        except PermissionError:
            if attempt < attempts:
                time.sleep(delay)
                continue
            # last attempt failed — on Windows try opening with shared access
            if os.name == "nt":
                try:
                    FILE_SHARE_READ = 0x00000001
                    FILE_SHARE_WRITE = 0x00000002
                    GENERIC_WRITE = 0x40000000
                    OPEN_ALWAYS = 4
                    FILE_ATTRIBUTE_NORMAL = 0x80

                    CreateFileW = ctypes.windll.kernel32.CreateFileW
                    CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, wintypes.LPVOID, wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE]
                    CreateFileW.restype = wintypes.HANDLE

                    handle = CreateFileW(OUTPUT_FILE, GENERIC_WRITE, FILE_SHARE_READ | FILE_SHARE_WRITE, None, OPEN_ALWAYS, FILE_ATTRIBUTE_NORMAL, None)
                    if handle and handle != wintypes.HANDLE(-1).value:
                        fd = msvcrt.open_osfhandle(handle, os.O_APPEND)
                        with os.fdopen(fd, "a", newline="") as file:
                            writer = csv.DictWriter(
                                file,
                                fieldnames=["time", "coin", "signal", "confidence", "price"]
                            )

                            if not file_exists:
                                writer.writeheader()

                            for row in data:
                                writer.writerow(row)

                        return
                except Exception:
                    pass

            # if we reach here, shared-open failed — inform user and raise
            print(json.dumps({
                "error": "PermissionError",
                "message": f"Could not write to {OUTPUT_FILE} after {attempts} attempts. Please close any program locking the file and rerun."
            }))
            raise

if __name__ == "__main__":
    run()
