
def analyze(df, lookback=20):
    """
    Basic liquidity sweep detector.
    Uses completed candles only.
    """

    required = {"open", "high", "low", "close"}

    if not required.issubset(df.columns):
        return {
            "signal": "WAIT",
            "reason": "Missing OHLC candle data"
        }

    if len(df) < lookback + 5:
        return {
            "signal": "WAIT",
            "reason": "Insufficient candle data"
        }

    data = df.iloc[:-1].copy()

    if len(data) < lookback + 2:
        return {
            "signal": "WAIT",
            "reason": "Insufficient completed candles"
        }

    previous = data.iloc[-2]
    current = data.iloc[-1]

    # Swing levels are calculated before the two latest candles.
    reference = data.iloc[-lookback-2:-2]

    swing_high = reference["high"].max()
    swing_low = reference["low"].min()

    # Bearish sweep: price breaks above high,
    # then closes back below that high.
    bearish_sweep = (
        current["high"] > swing_high
        and current["close"] < swing_high
        and current["close"] < current["open"]
    )

    # Bullish sweep: price breaks below low,
    # then closes back above that low.
    bullish_sweep = (
        current["low"] < swing_low
        and current["close"] > swing_low
        and current["close"] > current["open"]
    )

    if bullish_sweep:
        return {
            "signal": "BUY",
            "reason": "Bullish liquidity sweep below recent low",
            "level": float(swing_low)
        }

    if bearish_sweep:
        return {
            "signal": "SELL",
            "reason": "Bearish liquidity sweep above recent high",
            "level": float(swing_high)
        }

    return {
        "signal": "WAIT",
        "reason": "No confirmed liquidity sweep"
    }
