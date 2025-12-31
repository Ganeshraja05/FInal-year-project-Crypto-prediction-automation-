import logging
import pandas as pd
import numpy as np

logger = logging.getLogger(__name__)

# ===================== RSI =====================
def calculate_rsi(series, period=14):
    delta = series.diff()

    gain = delta.where(delta > 0, 0.0)
    loss = -delta.where(delta < 0, 0.0)

    avg_gain = gain.rolling(period).mean()
    avg_loss = loss.rolling(period).mean()

    rs = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))
    return rsi


# ===================== MACD =====================
def calculate_macd(series, fast=12, slow=26, signal=9):
    ema_fast = series.ewm(span=fast, adjust=False).mean()
    ema_slow = series.ewm(span=slow, adjust=False).mean()

    macd = ema_fast - ema_slow
    macd_signal = macd.ewm(span=signal, adjust=False).mean()

    return macd, macd_signal


# ===================== SMA =====================
def calculate_sma(series, period=20):
    return series.rolling(period).mean()


# ===================== BOLLINGER BANDS =====================
def calculate_bollinger_bands(series, period=20, std_factor=2):
    sma = series.rolling(period).mean()
    std = series.rolling(period).std()

    upper = sma + (std_factor * std)
    lower = sma - (std_factor * std)

    return upper, sma, lower


# ===================== MAIN INDICATOR PIPELINE =====================
def calculate_indicators(df):
    """
    Expected df columns:
    - close
    """

    df = df.copy()

    # RSI
    df["rsi"] = calculate_rsi(df["close"])

    # MACD
    df["macd"], df["macd_signal"] = calculate_macd(df["close"])

    # SMA
    df["sma_20"] = calculate_sma(df["close"], period=20)

    # Bollinger Bands
    df["bb_upper"], df["bb_middle"], df["bb_lower"] = calculate_bollinger_bands(
        df["close"], period=20
    )

    # Remove NaN rows caused by rolling indicators
    out = df.dropna().reset_index(drop=True)

    logger.info(
        "Indicators calculated: input_rows=%s output_rows=%s",
        len(df),
        len(out)
    )

    if not out.empty:
        logger.info("Last row indicators: %s", out.iloc[-1].to_dict())

    return out
