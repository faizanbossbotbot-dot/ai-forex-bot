
import MetaTrader5 as mt5
import pandas as pd
from datetime import datetime

SYMBOLS = [
    "EURUSD",
    "GBPUSD",
    "USDJPY",
    "AUDUSD",
    "NZDUSD",
    "USDCAD",
    "USDCHF"
]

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


def get_rates(symbol, timeframe, count=500):
    if not mt5.symbol_select(symbol, True):
        print("Symbol selection failed:", symbol)
        return None

    rates = mt5.copy_rates_from_pos(
        symbol,
        timeframe,
        0,
        count
    )

    if rates is None or len(rates) == 0:
        print("Candle data unavailable:", symbol)
        return None

    df = pd.DataFrame(rates)
    df["time"] = pd.to_datetime(df["time"], unit="s")

    return df


def get_tick(symbol):
    tick = mt5.symbol_info_tick(symbol)

    if tick is None:
        return None

    return {
        "symbol": symbol,
        "bid": tick.bid,
        "ask": tick.ask,
        "spread": round(tick.ask - tick.bid, 6),
        "time": datetime.fromtimestamp(tick.time)
    }


def get_market_data():
    market = {}

    for symbol in SYMBOLS:
        market[symbol] = {}

        tick = get_tick(symbol)
        market[symbol]["tick"] = tick

        for name, timeframe in TIMEFRAMES.items():
            market[symbol][name] = get_rates(
                symbol,
                timeframe,
                500
            )

    return market


if __name__ == "__main__":
    if connect():
        data = get_market_data()

        for symbol, info in data.items():
            print("\n", "=" * 40)
            print("PAIR:", symbol)
            print("LIVE PRICE:", info["tick"])

            candles = info["M15"]

            if candles is not None:
                print("\nLAST M15 CANDLES:")
                print(candles.tail(5).to_string(index=False))

        mt5.shutdown()
