
import pandas as pd


STRATEGY_NAME = "EMA Trend Following"


def analyze(df):
    """
    EMA 20/50/200 trend-following strategy.
    Input: MT5 candle DataFrame with a 'close' column.
    Output: BUY, SELL or WAIT with explanation.
    No trades are executed.
    """

    if df is None or len(df) < 210 or "close" not in df.columns:
        return {
            "strategy": STRATEGY_NAME,
            "signal": "WAIT",
            "reason": "Not enough candle data"
        }

    data = df.copy()

    # Use completed candles only (ignore the currently forming candle).
    close = pd.to_numeric(data["close"], errors="coerce").iloc[:-1].dropna()

    if len(close) < 200:
        return {
            "strategy": STRATEGY_NAME,
            "signal": "WAIT",
            "reason": "Not enough completed candles"
        }

    ema20 = close.ewm(span=20, adjust=False).mean().iloc[-1]
    ema50 = close.ewm(span=50, adjust=False).mean().iloc[-1]
    ema200 = close.ewm(span=200, adjust=False).mean().iloc[-1]

    previous_ema20 = close.ewm(span=20, adjust=False).mean().iloc[-2]
    previous_ema50 = close.ewm(span=50, adjust=False).mean().iloc[-2]

    if ema20 > ema50 > ema200 and ema20 > previous_ema20:
        signal = "BUY"
        reason = "Bullish EMA alignment with rising EMA20"

    elif ema20 < ema50 < ema200 and ema20 < previous_ema20:
        signal = "SELL"
        reason = "Bearish EMA alignment with falling EMA20"

    else:
        signal = "WAIT"
        reason = "EMA trend is mixed or not confirmed"

    return {
        "strategy": STRATEGY_NAME,
        "signal": signal,
        "reason": reason,
        "ema20": float(ema20),
        "ema50": float(ema50),
        "ema200": float(ema200)
    }
