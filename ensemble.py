def ensemble_decision(sma_signal, arima_signal, lstm_signal):
    signals = [sma_signal, arima_signal, lstm_signal]

    buy = signals.count("BUY")
    sell = signals.count("SELL")

    if buy >= 2:
        return "BUY"
    if sell >= 2:
        return "SELL"

    return "HOLD"
