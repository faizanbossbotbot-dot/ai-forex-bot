
import time
import MetaTrader5 as mt5

from multi_timeframe import (
    connect,
    get_live_symbols,
    get_market_data,
    SCAN_INTERVAL
)


def get_final_signal(data):
    timeframes = data.get("timeframes", {})

    required = ["M15", "H1", "H4"]
    signals = []

    for timeframe in required:
        result = timeframes.get(timeframe)

        if not result or "error" in result:
            return "WAIT", f"{timeframe} data unavailable"

        signal = result.get("signal", "WAIT")

        if signal not in ["BUY", "SELL"]:
            return "WAIT", f"{timeframe} confirmation missing"

        signals.append(signal)

    if all(signal == "BUY" for signal in signals):
        return "BUY", "M15, H1 and H4 all confirm BUY"

    if all(signal == "SELL" for signal in signals):
        return "SELL", "M15, H1 and H4 all confirm SELL"

    return "WAIT", "Timeframes disagree"


def scan_all_pairs():
    symbols = get_live_symbols()

    print("\nLIVE PAIRS FOUND:", len(symbols))
    print("\n========== FINAL CONFIRMED SIGNALS ==========")

    if not symbols:
        print("WAIT - NO FRESH MARKET DATA")
        return

    buy_count = 0
    sell_count = 0
    wait_count = 0

    for symbol in symbols:
        try:
            data = get_market_data(symbol)

            if data is None:
                print(f"{symbol}: WAIT | Live data unavailable")
                wait_count += 1
                continue

            final_signal, reason = get_final_signal(data)

            if final_signal == "BUY":
                buy_count += 1
            elif final_signal == "SELL":
                sell_count += 1
            else:
                wait_count += 1

            print(
                f"{symbol}: {final_signal} | "
                f"Bid: {data['bid']} | "
                f"Ask: {data['ask']} | "
                f"Reason: {reason}"
            )

        except Exception as error:
            print(f"{symbol}: WAIT | Analysis error: {error}")
            wait_count += 1

    print("\n========== SCAN SUMMARY ==========")
    print("BUY:", buy_count)
    print("SELL:", sell_count)
    print("WAIT:", wait_count)
    print("NO ORDERS PLACED - SIGNAL ONLY")


if __name__ == "__main__":
    if connect():
        try:
            while True:
                start_time = time.time()

                print("\n\n========== ALL PAIRS SIGNAL ENGINE ==========")
                scan_all_pairs()

                elapsed = time.time() - start_time
                wait_time = max(1, SCAN_INTERVAL - elapsed)

                print(f"\nNext scan in {wait_time:.0f} seconds...")
                time.sleep(wait_time)

        except KeyboardInterrupt:
            print("\nSCANNER STOPPED BY USER")

        finally:
            mt5.shutdown()
            print("MT5 DISCONNECTED")
