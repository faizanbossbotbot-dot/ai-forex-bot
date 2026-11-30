
import MetaTrader5 as mt5
import time
from datetime import datetime, timezone

# MetaQuotes-Demo observed server offset: UTC+2
# Daylight-saving changes may require updating this value.
BROKER_UTC_OFFSET_SECONDS = 7200

MAX_TICK_AGE_SECONDS = 30

SYMBOLS = [
    "EURUSD",
    "GBPUSD",
    "USDJPY",
    "AUDUSD"
]


def verify_symbol(symbol):
    info = mt5.symbol_info(symbol)

    if info is None:
        return False, "Symbol unavailable"

    if info.trade_mode == mt5.SYMBOL_TRADE_MODE_DISABLED:
        return False, "Trading disabled"

    if not mt5.symbol_select(symbol, True):
        return False, "Symbol selection failed"

    tick = mt5.symbol_info_tick(symbol)

    if tick is None:
        return False, "No tick received"

    if tick.bid <= 0 or tick.ask <= 0:
        return False, "Invalid price"

    if tick.ask < tick.bid:
        return False, "Invalid bid/ask"

    if tick.time_msc <= 0:
        return False, "Invalid tick timestamp"

    # Convert observed broker-server time to UTC.
    tick_utc = (
        tick.time_msc / 1000
        - BROKER_UTC_OFFSET_SECONDS
    )

    current_utc = time.time()
    age = current_utc - tick_utc

    if age < -2:
        return False, "Future timestamp - rejected"

    if age > MAX_TICK_AGE_SECONDS:
        return False, f"Stale tick: {age:.1f} seconds"

    return True, {
        "symbol": symbol,
        "bid": tick.bid,
        "ask": tick.ask,
        "spread": round(tick.ask - tick.bid, 8),
        "tick_age_seconds": round(age, 2),
        "tick_utc": datetime.fromtimestamp(
            tick_utc, timezone.utc
        ).isoformat(),
        "status": "FRESH PRICE VERIFIED"
    }


if __name__ == "__main__":
    if not mt5.initialize():
        print("MT5 CONNECTION ERROR:", mt5.last_error())
    else:
        try:
            print("LIVE PRICE VERIFICATION")
            print("=======================")
            print("Broker:", mt5.account_info().server)
            print("Broker UTC offset:", "+02:00")
            print("Maximum tick age:", MAX_TICK_AGE_SECONDS)

            for symbol in SYMBOLS:
                valid, result = verify_symbol(symbol)

                if valid:
                    print("\nPASSED:", result)
                else:
                    print("\nREJECTED:", symbol, "|", result)

        finally:
            mt5.shutdown()
