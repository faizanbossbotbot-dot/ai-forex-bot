"""Fail-closed market-data validation for research signals; no trading actions."""
from __future__ import annotations
from datetime import datetime, timezone
import math


def validate_market_data(*, bid, ask, tick_age_seconds, candles_by_tf,
                         required_timeframes=("M1", "M5", "M15", "H1", "H4"),
                         min_candles=210, max_tick_age=30.0,
                         spread_points=None, max_spread_points=1000.0):
    """Return {ok, status, reasons, metrics}; missing/invalid inputs fail closed.

    spread_points must be supplied by broker symbol metadata when available.
    The default cap is deliberately generous and configurable; callers should
    tune it per asset class/broker before relying on it.
    """
    reasons = []
    try:
        bid, ask, age = float(bid), float(ask), float(tick_age_seconds)
        if not all(math.isfinite(x) for x in (bid, ask, age)):
            reasons.append("Non-finite bid/ask/tick age")
        if bid <= 0 or ask <= 0:
            reasons.append("Bid and ask must be positive")
        if ask < bid:
            reasons.append("Ask is below bid")
        if age < -5:
            reasons.append("Tick timestamp is too far in the future")
        elif age > max_tick_age:
            reasons.append(f"Stale tick: {age:.1f}s exceeds {max_tick_age:.1f}s")
    except (TypeError, ValueError):
        bid = ask = age = None
        reasons.append("Missing or invalid tick values")

    if spread_points is not None:
        try:
            sp = float(spread_points)
            if not math.isfinite(sp) or sp < 0:
                reasons.append("Invalid broker spread points")
            elif sp > max_spread_points:
                reasons.append(f"Spread too wide: {sp:g} points exceeds {max_spread_points:g}")
        except (TypeError, ValueError):
            reasons.append("Invalid broker spread points")

    counts = {}
    candles_by_tf = candles_by_tf or {}
    for tf in required_timeframes:
        frame = candles_by_tf.get(tf)
        try:
            count = len(frame) if frame is not None else 0
        except TypeError:
            count = 0
        counts[tf] = count
        if count < min_candles:
            reasons.append(f"{tf}: insufficient candles ({count}/{min_candles})")

    return {
        "ok": not reasons,
        "status": "PASS" if not reasons else "WAIT",
        "reasons": reasons,
        "metrics": {"tick_age_seconds": age, "spread_points": spread_points,
                    "candle_counts": counts,
                    "checked_at_utc": datetime.now(timezone.utc).isoformat()},
    }
