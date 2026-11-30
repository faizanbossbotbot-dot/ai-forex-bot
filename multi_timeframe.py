
import MetaTrader5 as mt5
import pandas as pd
import time

from technical_analysis import analyze_candles
from market_data_quality import validate_market_data


# Scanner settings
SCAN_INTERVAL = 30
MAX_TICK_AGE = 30
CANDLE_COUNT = 500
UPDATE_CANDLE_COUNT = 10

# Broker UTC offset: verify when broker changes server time/DST
BROKER_UTC_OFFSET_SECONDS = 7200

TIMEFRAMES = {
    "M1": mt5.TIMEFRAME_M1,
    "M5": mt5.TIMEFRAME_M5,
    "M15": mt5.TIMEFRAME_M15,
    "H1": mt5.TIMEFRAME_H1,
    "H4": mt5.TIMEFRAME_H4
}

# In-memory candle cache
CANDLE_CACHE = {}


def connect():
    if not mt5.initialize():
        print("MT5 CONNECTION ERROR:", mt5.last_error())
        return False

    print("MT5 CONNECTED SUCCESSFULLY")
    return True


def get_tick_age(tick):
    broker_timestamp = tick.time_msc / 1000
    estimated_utc = (
        broker_timestamp - BROKER_UTC_OFFSET_SECONDS
    )
    return time.time() - estimated_utc


def get_live_symbols():
    all_symbols = mt5.symbols_get()

    if all_symbols is None:
        print("SYMBOL LIST ERROR:", mt5.last_error())
        return []

    live_symbols = []

    for item in all_symbols:
        symbol = item.name
        info = mt5.symbol_info(symbol)

        if info is None:
            continue

        if info.trade_mode == mt5.SYMBOL_TRADE_MODE_DISABLED:
            continue

        tick = mt5.symbol_info_tick(symbol)

        if tick is None:
            continue

        if tick.bid <= 0 or tick.ask <= 0:
            continue

        if tick.ask < tick.bid or tick.time_msc <= 0:
            continue

        age = get_tick_age(tick)

        if -5 <= age <= MAX_TICK_AGE:
            live_symbols.append(symbol)

    return sorted(set(live_symbols))


def get_cached_rates(symbol, timeframe):
    key = (symbol, timeframe)
    cached = CANDLE_CACHE.get(key)

    # First request: download full candle history
    if cached is None:
        rates = mt5.copy_rates_from_pos(
            symbol, timeframe, 0, CANDLE_COUNT
        )

        if rates is None or len(rates) == 0:
            return None

        df = pd.DataFrame(rates)
        df = df.drop_duplicates(subset="time")
        df = df.sort_values("time").reset_index(drop=True)

        CANDLE_CACHE[key] = df
        return df.copy()

    # Later requests: download only recent candles
    new_rates = mt5.copy_rates_from_pos(
        symbol, timeframe, 0, UPDATE_CANDLE_COUNT
    )

    if new_rates is None or len(new_rates) == 0:
        return cached.copy()

    new_df = pd.DataFrame(new_rates)

    combined = pd.concat(
        [cached, new_df],
        ignore_index=True
    )

    combined = combined.drop_duplicates(
        subset="time",
        keep="last"
    )

    combined = combined.sort_values(
        "time"
    ).reset_index(drop=True)

    # Keep the most recent 500 candles
    combined = combined.tail(CANDLE_COUNT).reset_index(drop=True)

    CANDLE_CACHE[key] = combined
    return combined.copy()


def get_market_data(symbol):
    tick = mt5.symbol_info_tick(symbol)

    if tick is None:
        return None

    if tick.bid <= 0 or tick.ask <= 0:
        return None

    if tick.ask < tick.bid or tick.time_msc <= 0:
        return None

    age = get_tick_age(tick)

    if age < -5 or age > MAX_TICK_AGE:
        return None

    result = {
        "symbol": symbol,
        "bid": tick.bid,
        "ask": tick.ask,
        "spread": tick.ask - tick.bid,
        "tick_age": round(age, 2),
        "timeframes": {}
    }

    # Load all required frames first; reject the entire symbol if its market
    # snapshot is incomplete or stale rather than emitting partial confidence.
    frames = {}
    for name, timeframe in TIMEFRAMES.items():
        try:
            frames[name] = get_cached_rates(symbol, timeframe)
        except Exception:
            frames[name] = None
    info = mt5.symbol_info(symbol)
    spread_points = getattr(info, "spread", None) if info is not None else None
    quality = validate_market_data(
        bid=tick.bid, ask=tick.ask, tick_age_seconds=age,
        candles_by_tf=frames, spread_points=spread_points,
        max_tick_age=MAX_TICK_AGE
    )
    result["data_quality"] = quality
    if not quality["ok"]:
        for name in TIMEFRAMES:
            result["timeframes"][name] = {
                "signal": "WAIT", "error": "Market data quality gate: " + "; ".join(quality["reasons"])
            }
        return result

    for name, timeframe in TIMEFRAMES.items():
        try:
            candles = frames.get(name)

            if candles is None or len(candles) < 210:
                result["timeframes"][name] = {
                    "signal": "WAIT",
                    "error": "Insufficient candle data"
                }
                continue

            analysis = analyze_candles(candles)

            if "error" in analysis:
                result["timeframes"][name] = {
                    "signal": "WAIT",
                    "error": analysis["error"]
                }
            else:
                result["timeframes"][name] = analysis

        except Exception as error:
            result["timeframes"][name] = {
                "signal": "WAIT",
                "error": str(error)
            }

    return result


def scan_market():
    symbols = get_live_symbols()

    print("\nLIVE SYMBOLS WITH FRESH TICKS:", len(symbols))

    if not symbols:
        print("NO FRESH MARKET DATA AVAILABLE")
        return

    for symbol in symbols:
        data = get_market_data(symbol)

        if data is None:
            print(symbol, "- LIVE DATA UNAVAILABLE")
            continue

        print("\n===================================")
        print("SYMBOL:", data["symbol"])
        print("BID:", data["bid"])
        print("ASK:", data["ask"])
        print("SPREAD:", round(data["spread"], 8))
        print("TICK AGE:", data["tick_age"], "seconds")

        for timeframe, analysis in data["timeframes"].items():
            print("\n---", timeframe, "---")

            if "error" in analysis:
                print("SIGNAL: WAIT")
                print("REASON:", analysis["error"])
                continue

            print("SIGNAL:", analysis["signal"])
            print("TREND:", analysis["trend"])
            print("SCORE:", analysis["score"])
            print("RSI:", analysis["rsi"])
            print("ADX:", analysis["adx"])
            print("ENTRY ESTIMATE:", analysis["entry"])
            print("STOP LOSS ESTIMATE:", analysis["stop_loss"])
            print("TAKE PROFIT ESTIMATE:", analysis["take_profit"])
            print("REASON:", analysis["reason"])


def run_scanner():
    if not connect():
        return

    try:
        while True:
            start_time = time.monotonic()

            print("\n========== LIVE MULTI-TIMEFRAME SCANNER ==========")
            scan_market()

            elapsed = time.monotonic() - start_time
            wait_time = max(0, SCAN_INTERVAL - elapsed)

            print(
                f"\nScan duration: {elapsed:.1f} seconds"
                f" | Next scan in {wait_time:.1f} seconds"
            )

            time.sleep(wait_time)

    except KeyboardInterrupt:
        print("\nSCANNER STOPPED BY USER")

    finally:
        mt5.shutdown()
        print("MT5 DISCONNECTED")


if __name__ == "__main__":
    run_scanner()
