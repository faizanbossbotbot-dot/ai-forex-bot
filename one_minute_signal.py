"""Read-only M1 signal calculator. Uses completed broker candles only."""
from __future__ import annotations

from datetime import datetime, timezone
import math
import time


def _value(row, key):
    try:
        return float(row[key])
    except (KeyError, TypeError, ValueError, IndexError):
        return float(getattr(row, key))


def _ema(values, period):
    alpha = 2.0 / (period + 1.0)
    result = values[0]
    for value in values[1:]:
        result = alpha * value + (1.0 - alpha) * result
    return result


def _rsi(closes, period=14):
    changes = [closes[i] - closes[i - 1] for i in range(1, len(closes))]
    recent = changes[-period:]
    gains = sum(max(x, 0.0) for x in recent) / period
    losses = sum(max(-x, 0.0) for x in recent) / period
    if losses == 0:
        return 100.0 if gains else 50.0
    return 100.0 - (100.0 / (1.0 + gains / losses))


def _atr(rows, period=14):
    trs = []
    previous_close = _value(rows[0], 'close')
    for row in rows[1:]:
        high, low, close = (_value(row, 'high'), _value(row, 'low'), _value(row, 'close'))
        trs.append(max(high - low, abs(high - previous_close), abs(low - previous_close)))
        previous_close = close
    recent = trs[-period:]
    return sum(recent) / len(recent) if recent else 0.0


def calculate_m1_signal(symbol, completed_rates, bid, ask, point, digits, tick_time=None, now=None):
    """Return only signal and levels. WAIT has no actionable price levels."""
    if completed_rates is None or len(completed_rates) < 40:
        raise ValueError('At least 40 completed M1 candles are required.')
    bid, ask, point = float(bid), float(ask), float(point)
    if not all(math.isfinite(x) and x > 0 for x in (bid, ask, point)) or ask < bid:
        raise ValueError('Broker quote is invalid.')
    if tick_time is not None:
        current = time.time() if now is None else float(now)
        age = current - float(tick_time)
        if age < -5 or age > 60:
            raise ValueError('Broker quote is stale; no signal generated.')

    # MT5 copy_rates_from_pos(..., start_pos=1, ...) excludes the live candle.
    rows = list(completed_rates)[-100:]
    closes = [_value(row, 'close') for row in rows]
    opens = [_value(row, 'open') for row in rows]
    if not all(math.isfinite(x) and x > 0 for x in closes + opens):
        raise ValueError('Candle data contains invalid prices.')

    fast = _ema(closes[-60:], 9)
    slow = _ema(closes[-80:], 21)
    rsi = _rsi(closes, 14)
    atr = _atr(rows[-30:], 14)
    last_close, last_open = closes[-1], opens[-1]
    prior_close = closes[-2]
    # Require trend, RSI momentum, and the latest completed candle to agree.
    direction = 'WAIT'
    if fast > slow and last_close > fast and last_close > last_open and last_close > prior_close and 52 <= rsi <= 72:
        direction = 'BUY'
    elif fast < slow and last_close < fast and last_close < last_open and last_close < prior_close and 28 <= rsi <= 48:
        direction = 'SELL'

    entry = sl = tp = None
    if direction == 'BUY':
        entry = ask
        sl = entry - 1.2 * atr
        tp = entry + 1.8 * atr
    elif direction == 'SELL':
        entry = bid
        sl = entry + 1.2 * atr
        tp = entry - 1.8 * atr

    def rounded(value):
        return round(float(value), int(digits)) if value is not None else None

    return {
        'symbol': str(symbol),
        'timeframe': 'M1',
        'signal': direction,
        'entry': rounded(entry),
        'sl': rounded(sl),
        'tp': rounded(tp),
    }
