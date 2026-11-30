
import pandas as pd


STRATEGY_NAME = "RSI Mean Reversion"


def analyze(df, period=14, oversold=30, overbought=70):
    """
    RSI Mean Reversion strategy.
    BUY: RSI crosses back above oversold level.
    SELL: RSI crosses back below overbought level.
    Uses completed candles only. Does not execute trades.
    """

    if df is None or "close" not in df.columns or len(df) < period + 5:
        return {
            "strategy": STRATEGY_NAME,
            "signal": "WAIT",
            "reason": "Not enough candle data"
        }

    close = pd.to_numeric(df["close"], errors="coerce").iloc[:-1].dropna()

    if len(close) < period + 2:
        return {
            "strategy": STRATEGY_NAME,
            "signal": "WAIT",
            "reason": "Not enough completed candles"
        }

    delta = close.diff()
    gains = delta.clip(lower=0)
    losses = -delta.clip(upper=0)

    avg_gain = gains.ewm(
        alpha=1 / period, adjust=False, min_periods=period
    ).mean()

    avg_loss = losses.ewm(
        alpha=1 / period, adjust=False, min_periods=period
    ).mean()

    rs = avg_gain / avg_loss.replace(0, float("nan"))
    rsi = 100 - (100 / (1 + rs))

    # Handle periods with gains but no losses.
    rsi = rsi.mask((avg_loss == 0) & (avg_gain > 0), 100)
    rsi = rsi.mask((avg_gain == 0) & (avg_loss > 0), 0)
    rsi = rsi.mask((avg_gain == 0) & (avg_loss == 0), 50)

    previous_rsi = float(rsi.iloc[-2])
    current_rsi = float(rsi.iloc[-1])

    if previous_rsi <= oversold and current_rsi > oversold:
        signal = "BUY"
        reason = "RSI crossed back above oversold level"

    elif previous_rsi >= overbought and current_rsi < overbought:
        signal = "SELL"
        reason = "RSI crossed back below overbought level"

    else:
        signal = "WAIT"
        reason = "No confirmed RSI reversal"

    return {
        "strategy": STRATEGY_NAME,
        "signal": signal,
        "reason": reason,
        "rsi": current_rsi,
        "previous_rsi": previous_rsi,
        "oversold": oversold,
        "overbought": overbought
    }
