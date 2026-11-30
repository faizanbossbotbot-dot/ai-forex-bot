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

    if tick is None or tick.bid <= 0 or tick.ask <= 0:
        continue

    live.append(s)

print("TOTAL BROKER SYMBOLS:", len(symbols))
print("LIVE SYMBOLS:", len(live))

print("\n========== BROKER CATEGORIES ==========")

categories = Counter()

for s in live:
    path = (s.path or "").lower()

    if "forex" in path or "currency" in path:
        category = "FOREX"
    elif "metal" in path or "gold" in path or "silver" in path:
        category = "METALS"
    elif "crypto" in path:
        category = "CRYPTO"
    elif "index" in path or "indices" in path:
        category = "INDICES"
    elif "stock" in path or "share" in path:
        category = "STOCKS"
    elif "energy" in path or "oil" in path:
        category = "ENERGY"
    else:
        category = "OTHER"

    categories[category] += 1

for name, count in categories.most_common():
    print(f"{name}: {count}")

print("\n========== LIVE SYMBOL SAMPLE ==========")

for s in live[:50]:
    print(s.name, "|", s.path, "|", "Bid:", s.bid, "Ask:", s.ask)

mt5.shutdown()
print("\nMT5 DISCONNECTED")