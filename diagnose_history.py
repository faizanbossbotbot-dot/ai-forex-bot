import MetaTrader5 as mt5
import pandas as pd
from datetime import datetime, timezone

TIMEFRAMES = {
    "M1": mt5.TIMEFRAME_M1,
    "M5": mt5.TIMEFRAME_M5,
    "M15": mt5.TIMEFRAME_M15,
    "H1": mt5.TIMEFRAME_H1,
    "H4": mt5.TIMEFRAME_H4,
}

TEST_SYMBOLS = [
    "EURUSD", "GBPUSD", "USDJPY", "XAUUSD",
    "AUDUSD", "USDCAD", "USDCHF", "EURJPY",
    "GBPJPY", "BTCUSD"
]

if not mt5.initialize():
    print("MT5 CONNECTION ERROR:", mt5.last_error())
    raise SystemExit

symbols = {s.name for s in mt5.symbols_get() or []}

print("MT5 CONNECTED")
print("Testing historical candles without symbol_select()")

for symbol in TEST_SYMBOLS:
    if symbol not in symbols:
        print(f"\n{symbol}: NOT FOUND")
        continue

    print(f"\n========== {symbol} ==========")

    for name, timeframe in TIMEFRAMES.items():
        rates = mt5.copy_rates_from_pos(symbol, timeframe, 0, 250)

        if rates is None:
            print(f"{name}: ERROR {mt5.last_error()}")
        else:
            df = pd.DataFrame(rates)
            print(f"{name}: {len(df)} candles")

mt5.shutdown()
print("\nMT5 DISCONNECTED")