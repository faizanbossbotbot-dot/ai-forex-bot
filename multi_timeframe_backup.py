
import MetaTrader5 as mt5
import pandas as pd
import time

from technical_analysis import analyze_candles


# Scanner settings
SCAN_INTERVAL = 30
MAX_TICK_AGE = 30

# MT5 broker server time adjustment
BROKER_UTC_OFFSET_SECONDS = 7200

# Timeframes
TIMEFRAMES = {
    "M1": mt5.TIMEFRAME_M1,
    "M5": mt5.TIMEFRAME_M5,
    "M15": mt5.TIMEFRAME_M15,
    "H1": mt5.TIMEFRAME_H1,
    "H4": mt5.TIMEFRAME_H4
}


def connect():
    if not mt5.initialize():
        print("MT5 CONNECTION ERROR:", mt5.last_error())
        return False

    print("MT5 CONNECTED SUCCESSFULLY")
    return True


def get_tick_age(tick):
    broker_timestamp = tick.time_msc / 1000
    estimated_utc_timestamp = (
        broker_timestamp - BROKER_UTC_OFFSET_SECONDS
    )

    return time.time() - estimated_utc_timestamp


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

        # Do not reject a symbol just because symbol_select returns False.
        tick = mt5.symbol_info_tick(symbol)

        if tick is None:
            continue

        if tick.bid <= 0 or tick.ask <= 0:
            continue

        if tick.ask < tick.bid or tick.time_msc <= 0:
            continue

        age = get_tick_age(tick)

        if age < -5 or age > MAX_TICK_AGE:
            continue

        live_symbols.append(symbol)

    return sorted(set(live_symbols))


def get_market_data(symbol):
    tick = mt5.symbol_info_tick(symbol)

    if tick is None:
        return None

    if tick.bid <= 0 or tick.ask <= 0:
        return None

    if tick.ask < tick.bid:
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

    for name, timeframe in TIMEFRAMES.items():

        rates = mt5.copy_rates_from_pos(
            symbol,
            timeframe,
            0,
            500
        )

        if rates is None or len(rates) < 210:
            result["timeframes"][name] = {
                "signal": "WAIT",
                "reason": "Insufficient candle data"
            }
            continue

        candles = pd.DataFrame(rates)

        analysis = analyze_candles(candles)

        if "error" in analysis:
            result["timeframes"][name] = {
                "signal": "WAIT",
                "reason": analysis["error"]
            }
        else:
            result["timeframes"][name] = analysis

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
            print("\n", symbol, "- LIVE DATA UNAVAILABLE")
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


if __name__ == "__main__":

    if connect():

        try:
            while True:

                start_time = time.time()

                print("\n========== LIVE MULTI-TIMEFRAME SCANNER ==========")

                scan_market()

                elapsed = time.time() - start_time
                wait_time = max(1, SCAN_INTERVAL - elapsed)

                print(f"\nNext scan in {wait_time:.0f} seconds...")

                time.sleep(wait_time)

        except KeyboardInterrupt:
            print("\nSCANNER STOPPED BY USER")

        finally:
            mt5.shutdown()
            print("MT5 DISCONNECTED")
