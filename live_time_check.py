
import MetaTrader5 as mt5
from datetime import datetime, timezone
import time

if not mt5.initialize():
    print("MT5 ERROR:", mt5.last_error())
    raise SystemExit

print("MT5 CONNECTED")
print("Computer UTC:", datetime.now(timezone.utc))
print("Computer timestamp:", time.time())

for symbol in ["EURUSD", "GBPUSD", "USDJPY", "XAUUSD"]:
    info = mt5.symbol_info(symbol)

    if info is None:
        print("\n", symbol, "- NOT FOUND")
        continue

    mt5.symbol_select(symbol, True)
    tick = mt5.symbol_info_tick(symbol)

    if tick is None:
        print("\n", symbol, "- NO TICK")
        continue

    broker_time = datetime.fromtimestamp(
        tick.time_msc / 1000,
        timezone.utc
    )

    print("\nSYMBOL:", symbol)
    print("Trade mode:", info.trade_mode)
    print("Bid:", tick.bid)
    print("Ask:", tick.ask)
    print("Tick time:", broker_time)
    print("Age without offset:", round(time.time() - tick.time_msc / 1000, 2))
    print("Age with +2h offset:", round(time.time() - (tick.time_msc / 1000 - 7200), 2))

mt5.shutdown()
