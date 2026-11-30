
import pandas as pd


STRATEGY_NAME = "Breakout & Retest"


def analyze(df, lookback=30, tolerance=0.0015):
    """
    Detects a breakout followed by a retest.
    BUY: Previous candle closes above resistance; latest candle
         retests that level and closes bullish above it.
    SELL: Previous candle closes below support; latest candle
          retests that level and closes bearish below it.
    Uses completed candles only. No trade execution.
    """

    required = {"open", "high", "low", "close"}

    if df is None or not required.issubset(df.columns) or len(df) < lookback + 4:
        return {
            "strategy": STRATEGY_NAME,
            "signal": "WAIT",
            "reason": "Insufficient OHLC candle data"
        }

    data = df[list(required)].copy()
    data = data.apply(pd.to_numeric, errors="coerce").dropna()
    data = data.iloc[:-1]  # Ignore forming candle.

    if len(data) < lookback + 3:
        return {
            "strategy": STRATEGY_NAME,
            "signal": "WAIT",
            "reason": "Not enough completed candles"
        }

    previous = data.iloc[-2]
    latest = data.iloc[-1]

    # Calculate levels before the breakout candle.
    reference = data.iloc[-(lookback + 2):-2]
    resistance = float(reference["high"].max())
    support = float(reference["low"].min())

    previous_close = float(previous["close"])
    latest_close = float(latest["close"])
    latest_open = float(latest["open"])
    latest_low = float(latest["low"])
    latest_high = float(latest["high"])

    # Breakout and successful retest.
    bullish_breakout = previous_close > resistance
    bullish_retest = (
        latest_low <= resistance * (1 + tolerance)
        and latest_close > resistance
        and latest_close > latest_open
    )

    bearish_breakout = previous_close < support
    bearish_retest = (
        latest_high >= support * (1 - tolerance)
        and latest_close < support
        and latest_close < latest_open
    )

    if bullish_breakout and bullish_retest:
        signal = "BUY"
        reason = "Resistance breakout followed by bullish retest"

    elif bearish_breakout and bearish_retest:
        signal = "SELL"
        reason = "Support breakdown followed by bearish retest"

    else:
        signal = "WAIT"
        reason = "No confirmed breakout and retest pattern"

    return {
        "strategy": STRATEGY_NAME,
        "signal": signal,
        "reason": reason,
        "support": support,
        "resistance": resistance,
        "latest_close": latest_close
    }
