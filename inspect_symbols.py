import MetaTrader5 as mt5
from collections import Counter

if not mt5.initialize():
    print("MT5 ERROR:", mt5.last_error())
    raise SystemExit

symbols = mt5.symbols_get() or []
disabled = mt5.SYMBOL_TRADE_MODE_DISABLED

live = []

for s in symbols:
    if s.trade_mode == disabled:
        continue

    tick = mt5.symbol_info_tick(s.name)
    if not tick or tick.bid <= 0 or tick.ask < tick.bid:
        continue

    live.append((s, tick))

print("LIVE SYMBOLS:", len(live))

print("\n========== PATH COUNTS ==========")
paths = Counter((s.path or "EMPTY").split("\\")[0] for s, t in live)

for path, count in paths.most_common():
    print(path, ":", count)

print("\n========== SYMBOL DETAILS ==========")

for s, tick in live:
    spread = tick.ask - tick.bid
    print(
        f"{s.name} | Path={s.path} | "
        f"CalcMode={s.trade_calc_mode} | "
        f"Digits={s.digits} | "
        f"Bid={tick.bid} | Ask={tick.ask} | "
        f"Spread={spread}"
    )

mt5.shutdown()
print("\nMT5 DISCONNECTED")