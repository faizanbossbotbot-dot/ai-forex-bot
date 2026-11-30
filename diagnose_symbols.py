
import MetaTrader5 as mt5
from multi_timeframe import get_live_symbols

TIMEFRAMES = {
    "M1": mt5.TIMEFRAME_M1,
    "M5": mt5.TIMEFRAME_M5,
    "M15": mt5.TIMEFRAME_M15,
    "H1": mt5.TIMEFRAME_H1,
    "H4": mt5.TIMEFRAME_H4
}

CANDLE_COUNT = 250
MINIMUM_CANDLES = 210


def main():
    if not mt5.initialize():
        print("MT5 CONNECTION ERROR:", mt5.last_error())
        return

    try:
        print("MT5 CONNECTED")

        symbols = get_live_symbols()
        print("LIVE SYMBOLS:", len(symbols))
        print("CHECKING HISTORICAL CANDLES...\n")

        complete = []
        partial = []
        unavailable = []

        for index, symbol in enumerate(symbols, start=1):
            results = {}
            valid_count = 0

            for name, timeframe in TIMEFRAMES.items():
                rates = mt5.copy_rates_from_pos(
                    symbol,
                    timeframe,
                    0,
                    CANDLE_COUNT
                )

                count = 0 if rates is None else len(rates)
                results[name] = count

                if count >= MINIMUM_CANDLES:
                    valid_count += 1

            if valid_count == len(TIMEFRAMES):
                complete.append(symbol)
            elif valid_count > 0:
                partial.append((symbol, results))
            else:
                unavailable.append(symbol)

            print(
                f"[{index}/{len(symbols)}] {symbol}: "
                + " | ".join(
                    f"{name}={results[name]}"
                    for name in TIMEFRAMES
                )
            )

        print("\n========== FINAL REPORT ==========")
        print("TOTAL LIVE SYMBOLS:", len(symbols))
        print("COMPLETE SYMBOLS:", len(complete))
        print("PARTIAL SYMBOLS:", len(partial))
        print("NO USABLE TIMEFRAME:", len(unavailable))

        print("\nCOMPLETE SYMBOL LIST:")
        print(complete)

        print("\nPARTIAL SYMBOL DETAILS:")
        for symbol, results in partial:
            print(symbol, results)

        print("\nNO USABLE DATA:")
        print(unavailable)

    finally:
        mt5.shutdown()
        print("\nMT5 DISCONNECTED")


if __name__ == "__main__":
    main()
