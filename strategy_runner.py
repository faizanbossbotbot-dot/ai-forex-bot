"""Multi-strategy, multi-timeframe research runner. No order execution."""
from __future__ import annotations

TIMEFRAME_NAMES = ("M1", "M5", "M15", "H1", "H4")
CANDLE_COUNT = 300
MIN_VOTES = 3


def consensus(signals, min_votes=MIN_VOTES):
    clean = [str(s).upper() for s in signals if str(s).upper() in ("BUY", "SELL", "WAIT")]
    buys, sells, waits = clean.count("BUY"), clean.count("SELL"), clean.count("WAIT")
    if buys >= min_votes and buys > sells:
        final = "BUY"
    elif sells >= min_votes and sells > buys:
        final = "SELL"
    else:
        final = "WAIT"
    total = len(clean)
    return {"signal": final, "buy_votes": buys, "sell_votes": sells, "wait_votes": waits,
            "valid_votes": total, "agreement_pct": round(100 * max(buys, sells) / total, 1) if total else 0,
            "minimum_votes": min_votes}


def analyze_frame(df, strategies):
    results = []
    for name, strategy in strategies.items():
        try:
            raw = strategy(df)
            raw = raw if isinstance(raw, dict) else {}
            sig = str(raw.get("signal", "WAIT")).upper()
            if sig not in ("BUY", "SELL", "WAIT"):
                sig = "WAIT"
            results.append({"strategy": name, "signal": sig,
                            "reason": str(raw.get("reason", "No explanation"))[:300],
                            "metrics": {k: v for k, v in raw.items() if k not in ("strategy", "signal", "reason") and isinstance(v, (str, int, float, bool, type(None)))}})
        except Exception as exc:
            results.append({"strategy": name, "signal": "WAIT", "reason": "Strategy error: " + str(exc)[:180], "error": True})
    vote = consensus([r["signal"] for r in results])
    return {"strategies": results, "consensus": vote}


def analyze_symbol(symbol, mt5_module=None, pandas_module=None, strategy_name="all"):
    """Fetch closed-candle history from MT5 and analyze each timeframe."""
    if mt5_module is None:
        import MetaTrader5 as mt5_module
    if pandas_module is None:
        import pandas as pandas_module
    from strategies import STRATEGIES
    if strategy_name != "all":
        if strategy_name not in STRATEGIES:
            return {"error": "Unknown strategy selection", "available_strategies": sorted(STRATEGIES)}
        STRATEGIES = {strategy_name: STRATEGIES[strategy_name]}

    timeframe_map = {
        "M1": mt5_module.TIMEFRAME_M1, "M5": mt5_module.TIMEFRAME_M5,
        "M15": mt5_module.TIMEFRAME_M15, "H1": mt5_module.TIMEFRAME_H1,
        "H4": mt5_module.TIMEFRAME_H4,
    }
    if not mt5_module.initialize():
        return {"error": "MT5 connection failed", "detail": str(mt5_module.last_error())}
    try:
        if not mt5_module.symbol_select(symbol, True):
            return {"error": "Symbol unavailable in MT5 Market Watch", "symbol": symbol}
        frames = {}
        for name, timeframe in timeframe_map.items():
            rates = mt5_module.copy_rates_from_pos(symbol, timeframe, 0, CANDLE_COUNT)
            if rates is None or len(rates) < 220:
                frames[name] = {"error": "Insufficient candle history", "bars": 0 if rates is None else len(rates)}
                continue
            df = pandas_module.DataFrame(rates)
            # Strategies independently exclude the currently forming candle.
            frames[name] = {"bars": len(df), **analyze_frame(df, STRATEGIES)}
        frame_votes = [v["consensus"]["signal"] for v in frames.values() if "consensus" in v]
        overall = consensus(frame_votes, min_votes=3)
        tick = mt5_module.symbol_info_tick(symbol)
        return {"symbol": symbol, "timeframes": frames, "overall": overall,
                "strategies_per_timeframe": len(STRATEGIES), "strategy_selected": strategy_name, "available_strategies": sorted(__import__("strategies").STRATEGIES), "timeframes_requested": list(TIMEFRAME_NAMES),
                "tick_time": int(tick.time) if tick else None,
                "note": "Research consensus only; not a probability, not a guaranteed signal, and no orders are sent."}
    finally:
        mt5_module.shutdown()
