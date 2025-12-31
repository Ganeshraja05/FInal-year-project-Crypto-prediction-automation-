import logging
import pandas as pd
from config import CONFIG
from indicators import calculate_sma, calculate_bollinger_bands

logger = logging.getLogger(__name__)


def predict_price(df):
    last = df.iloc[-1]
    prev = df.iloc[-2]

    # Configurable thresholds (defaults are looser to generate more signals)
    pred_cfg = CONFIG.get("prediction", {})
    rsi_buy = pred_cfg.get("rsi_buy_threshold", 50)      # previously 30
    rsi_sell = pred_cfg.get("rsi_sell_threshold", 50)    # previously 70
    require_macd = pred_cfg.get("require_macd_cross", True)

    signal = "HOLD"

    macd_cross_buy = last["macd"] > last["macd_signal"]
    macd_cross_sell = last["macd"] < last["macd_signal"]

    if last["rsi"] < rsi_buy and (not require_macd or macd_cross_buy):
        signal = "BUY"
    elif last["rsi"] > rsi_sell and (not require_macd or macd_cross_sell):
        signal = "SELL"

    confidence = round(abs(last["macd"] - last["macd_signal"]), 4)

    logger.info("Predict for %s: prev=%s last=%s -> signal=%s confidence=%s",
                df.index[-1], prev.to_dict(), last.to_dict(), signal, confidence)

    return signal, confidence, round(last["close"], 2)


def generate_signal(close_prices, current_price):
    # normalize input to a pandas Series
    series = pd.Series(close_prices)

    sma_series = calculate_sma(series, 20)
    upper_series, mid_series, lower_series = calculate_bollinger_bands(series, 20)

    # get last values
    try:
        sma_20 = float(sma_series.iloc[-1])
        upper = float(upper_series.iloc[-1])
        lower = float(lower_series.iloc[-1])
    except Exception:
        return "HOLD", 0.0

    confidence = 0.0

    # BUY CONDITION
    if current_price < lower and current_price > sma_20:
        confidence = abs(current_price - lower) / lower
        return "BUY", round(confidence, 4)

    # SELL CONDITION
    if current_price > upper and current_price < sma_20:
        confidence = abs(current_price - upper) / upper
        return "SELL", round(confidence, 4)

    return "HOLD", 0.0

    if sma_20 is None or upper is None:
        return "HOLD", 0.0

    confidence = 0.0

    # BUY CONDITION
    if current_price < lower and current_price > sma_20:
        confidence = abs(current_price - lower) / lower
        return "BUY", round(confidence, 4)

    # SELL CONDITION
    if current_price > upper and current_price < sma_20:
        confidence = abs(current_price - upper) / upper
        return "SELL", round(confidence, 4)

    return "HOLD", 0.0
