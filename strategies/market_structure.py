
import pandas as pd


STRATEGY_NAME = "Market Structure BOS & CHoCH"


def analyze(df, swing_window=3, lookback=120):
    """
    Rule-based market structure analysis.

    BOS: Price breaks a previous confirmed swing level
         in the direction of the existing structure.

    CHoCH: Price breaks the opposite swing level,
           suggesting a possible structure change.

    Uses completed candles only. No trade execution.
    """

    required = {"high", "low", "close"}

    if df is None or not required.issubset(df.columns):
        return {
            "strategy": STRATEGY_NAME,
            "signal": "WAIT",
            "reason": "Required candle columns are missing"
        }

    data = df[list(required)].copy()
    data = data.apply(pd.to_numeric, errors="coerce").dropna()
    data = data.iloc[:-1]

    if len(data) < lookback:
        return {
            "strategy": STRATEGY_NAME,
            "signal": "WAIT",
            "reason": "Not enough completed candles"
        }

    data = data.iloc[-lookback:].reset_index(drop=True)

    highs = data["high"]
    lows = data["low"]

    swing_highs = []
    swing_lows = []

    # Confirm swing points only after right-side candles exist.
    for i in range(swing_window, len(data) - swing_window):
        high_window = highs.iloc[
            i - swing_window:i + swing_window + 1
        ]
        low_window = lows.iloc[
            i - swing_window:i + swing_window + 1
        ]

        if highs.iloc[i] == high_window.max():
            swing_highs.append((i, float(highs.iloc[i])))

        if lows.iloc[i] == low_window.min():
            swing_lows.append((i, float(lows.iloc[i])))

    if len(swing_highs) < 2 or len(swing_lows) < 2:
        return {
            "strategy": STRATEGY_NAME,
            "signal": "WAIT",
            "reason": "Not enough confirmed swing points"
        }

    previous_high = swing_highs[-2][1]
    latest_high = swing_highs[-1][1]
    previous_low = swing_lows[-2][1]
    latest_low = swing_lows[-1][1]

    close = float(data["close"].iloc[-1])
    previous_close = float(data["close"].iloc[-2])

    bullish_structure = (
        latest_high > previous_high
        and latest_low > previous_low
    )

    bearish_structure = (
        latest_high < previous_high
        and latest_low < previous_low
    )

    signal = "WAIT"
    event = "NONE"

    if bullish_structure and close < previous_low:
        event = "BEARISH CHOCH"
        signal = "SELL"

    elif bearish_structure and close > previous_high:
        event = "BULLISH CHOCH"
        signal = "BUY"

    elif bullish_structure and close > latest_high:
        event = "BULLISH BOS"
        signal = "BUY"

    elif bearish_structure and close < latest_low:
        event = "BEARISH BOS"
        signal = "SELL"

    return {
        "strategy": STRATEGY_NAME,
        "signal": signal,
        "event": event,
        "reason": (
            "Confirmed " + event
            if event != "NONE"
            else "No confirmed BOS or CHoCH"
        ),
        "previous_swing_high": previous_high,
        "latest_swing_high": latest_high,
        "previous_swing_low": previous_low,
        "latest_swing_low": latest_low,
        "close": close,
        "previous_close": previous_close
    }
