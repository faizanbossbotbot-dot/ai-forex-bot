
import MetaTrader5 as mt5
import pandas as pd

from strategies import STRATEGIES


TIMEFRAMES = {
    "M1": mt5.TIMEFRAME_M1,
    "M5": mt5.TIMEFRAME_M5,
    "M15": mt5.TIMEFRAME_M15,
    "H1": mt5.TIMEFRAME_H1,
    "H4": mt5.TIMEFRAME_H4,
}


def main():
    if not mt5.initialize():
        print("MT5 connection failed:", mt5.last_error())
        return

    try:
        symbol = input("Enter symbol (e.g. EURUSD): ").strip().upper()

        if not symbol:
            print("Symbol is required.")
            return

        print("\nSymbol:", symbol)
        print("=" * 65)

        for name, timeframe in TIMEFRAMES.items():
            print(f"\n--- {name} ---")

            rates = mt5.copy_rates_from_pos(
                symbol, timeframe, 0, 300
            )

            if rates is None or len(rates) < 220:
                print("Insufficient candle data:", mt5.last_error())
                continue

            df = pd.DataFrame(rates)

            for strategy_name, strategy in STRATEGIES.items():
                try:
                    result = strategy(df)

                    print(
                        f"{strategy_name}: "
                        f"{result.get('signal', 'ERROR')} | "
                        f"{result.get('reason', '')}"
                    )

                except Exception as error:
                    print(f"{strategy_name}: ERROR | {error}")

        print("\nAnalysis complete. No trades were placed.")

    finally:
        mt5.shutdown()


if __name__ == "__main__":
    main()
