
import pandas as pd

from ta.trend import EMAIndicator, MACD, ADXIndicator
from ta.momentum import RSIIndicator
from ta.volatility import AverageTrueRange, BollingerBands


def analyze_candles(df):

    if df is None or len(df) < 210:
        return {"error": "Not enough candle data"}

    required = ["open", "high", "low", "close"]

    if not all(col in df.columns for col in required):
        return {"error": "Required candle columns missing"}

    data = df.iloc[:-1].copy()

    if len(data) < 200:
        return {"error": "Not enough completed candles"}

    if data[required].isnull().any().any():
        return {"error": "Missing candle values"}

    if not (data["high"] >= data["low"]).all():
        return {"error": "Invalid candle prices"}

    # Indicators
    data["EMA20"] = EMAIndicator(
        close=data["close"], window=20
    ).ema_indicator()

    data["EMA50"] = EMAIndicator(
        close=data["close"], window=50
    ).ema_indicator()

    data["EMA200"] = EMAIndicator(
        close=data["close"], window=200
    ).ema_indicator()

    data["RSI"] = RSIIndicator(
        close=data["close"], window=14
    ).rsi()

    macd = MACD(close=data["close"])

    data["MACD"] = macd.macd()
    data["MACD_SIGNAL"] = macd.macd_signal()

    atr = AverageTrueRange(
        high=data["high"],
        low=data["low"],
        close=data["close"],
        window=14
    )

    data["ATR"] = atr.average_true_range()

    adx = ADXIndicator(
        high=data["high"],
        low=data["low"],
        close=data["close"],
        window=14
    )

    data["ADX"] = adx.adx()

    bb = BollingerBands(close=data["close"], window=20)

    data["BB_HIGH"] = bb.bollinger_hband()
    data["BB_LOW"] = bb.bollinger_lband()

    latest = data.iloc[-1]

    if latest.isna().any():
        return {"error": "Indicator data unavailable"}

    price = float(latest["close"])
    atr_value = float(latest["ATR"])
    rsi = float(latest["RSI"])
    adx_value = float(latest["ADX"])

    if atr_value <= 0 or price <= 0:
        return {"error": "Invalid ATR or price"}

    # Trend
    if latest["EMA20"] > latest["EMA50"] > latest["EMA200"]:
        trend = "BULLISH"
    elif latest["EMA20"] < latest["EMA50"] < latest["EMA200"]:
        trend = "BEARISH"
    else:
        trend = "SIDEWAYS"

    # Signal score
    score = 0

    if trend == "BULLISH":
        score += 2
    elif trend == "BEARISH":
        score -= 2

    if rsi > 50:
        score += 1
    elif rsi < 50:
        score -= 1

    if latest["MACD"] > latest["MACD_SIGNAL"]:
        score += 1
    else:
        score -= 1

    if adx_value < 20:
        signal = "WAIT"
        reason = "Trend strength is weak"

    elif score >= 3 and rsi < 70:
        signal = "BUY"
        reason = "Bullish trend and momentum"

    elif score <= -3 and rsi > 30:
        signal = "SELL"
        reason = "Bearish trend and momentum"

    else:
        signal = "WAIT"
        reason = "No strong confirmed setup"

    # Dynamic SL and TP estimates
    entry = None
    stop_loss = None
    take_profit = None

    if signal == "BUY":
        entry = price
        stop_loss = price - (atr_value * 1.5)
        take_profit = price + (atr_value * 3.0)

    elif signal == "SELL":
        entry = price
        stop_loss = price + (atr_value * 1.5)
        take_profit = price - (atr_value * 3.0)

    return {
        "signal": signal,
        "reason": reason,
        "score": score,
        "price": round(price, 6),
        "trend": trend,
        "rsi": round(rsi, 2),
        "adx": round(adx_value, 2),
        "ema20": round(float(latest["EMA20"]), 6),
        "ema50": round(float(latest["EMA50"]), 6),
        "ema200": round(float(latest["EMA200"]), 6),
        "macd": round(float(latest["MACD"]), 6),
        "macd_signal": round(float(latest["MACD_SIGNAL"]), 6),
        "atr": round(atr_value, 6),
        "bollinger_high": round(float(latest["BB_HIGH"]), 6),
        "bollinger_low": round(float(latest["BB_LOW"]), 6),
        "entry": round(entry, 6) if entry is not None else None,
        "stop_loss": round(stop_loss, 6) if stop_loss is not None else None,
        "take_profit": round(take_profit, 6) if take_profit is not None else None
    }


if __name__ == "__main__":
    from market_data import connect, get_rates, mt5

    if connect():
        try:
            candles = get_rates(
                "EURUSD",
                mt5.TIMEFRAME_M15,
                500
            )

            result = analyze_candles(candles)

            print("\n===== EURUSD SIGNAL ANALYSIS =====")

            for key, value in result.items():
                print(f"{key.upper()}: {value}")

        finally:
            mt5.shutdown()
