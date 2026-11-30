
import pandas as pd


STRATEGY_NAME = "Price Action Support & Resistance"


def analyze(df, lookback=50, tolerance=0.001):
    """
    Finds recent support and resistance using completed candles.
    BUY: bullish rejection near support.
    SELL: bearish rejection near resistance.
    No trade execution.
    """

    required = {"open", "high", "low", "close"}

    if df is None or not required.issubset(df.columns) or len(df) < lookback + 2:
        return {
            "strategy": STRATEGY_NAME,
            "signal": "WAIT",
            "reason": "Insufficient OHLC candle data"
        }

    data = df[list(required)].copy()
    data = data.apply(pd.to_numeric, errors="coerce").dropna()

    # Exclude the currently forming candle.
    data = data.iloc[:-1]

    if len(data) < lookback + 1:
        return {
            "strategy": STRATEGY_NAME,
            "signal": "WAIT",
            "reason": "Not enough completed candles"
        }

    candle = data.iloc[-1]
    previous = data.iloc[-2]
    recent = data.iloc[-(lookback + 1):-1]

    support = float(recent["low"].min())
    resistance = float(recent["high"].max())

    close = float(candle["close"])
    open_price = float(candle["open"])
    low = float(candle["low"])
    high = float(candle["high"])

    candle_range = high - low

    if candle_range <= 0:
        return {
            "strategy": STRATEGY_NAME,
            "signal": "WAIT",
            "reason": "Invalid candle range"
        }

    lower_wick = min(open_price, close) - low
    upper_wick = high - max(open_price, close)

    near_support = abs(low - support) / max(abs(support), 1e-12) <= tolerance
    near_resistance = abs(high - resistance) / max(abs(resistance), 1e-12) <= tolerance

    bullish_rejection = (
        close > open_price
        and lower_wick > candle_range * 0.35
        and close > float(previous["close"])
    )

    bearish_rejection = (
        close < open_price
        and upper_wick > candle_range * 0.35
        and close < float(previous["close"])
    )

    if near_support and bullish_rejection:
        signal = "BUY"
        reason = "Bullish rejection detected near support"

    elif near_resistance and bearish_rejection:
        signal = "SELL"
        reason = "Bearish rejection detected near resistance"

    else:
        signal = "WAIT"
        reason = "No confirmed rejection at support or resistance"

    return {
        "strategy": STRATEGY_NAME,
        "signal": signal,
        "reason": reason,
        "support": support,
        "resistance": resistance,
        "candle_close": close
    }
