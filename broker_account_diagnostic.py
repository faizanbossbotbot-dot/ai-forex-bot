
import MetaTrader5 as mt5

TEST_SYMBOLS = ["EURJPY", "USDCAD", "EURUSD", "XAUUSD"]


def main():
    if not mt5.initialize():
        print("MT5 connection failed:", mt5.last_error())
        return

    try:
        account = mt5.account_info()

        if account is None:
            print("Account information unavailable:", mt5.last_error())
            return

        print("\n========== ACCOUNT INFORMATION ==========")
        print("Balance:", account.balance)
        print("Equity:", account.equity)
        print("Profit:", account.profit)
        print("Margin:", account.margin)
        print("Free Margin:", account.margin_free)
        print("Margin Level:", account.margin_level)
        print("Currency:", account.currency)
        print("Leverage:", account.leverage)
        print("Trade Allowed:", account.trade_allowed)
        print("Expert Trading Allowed:", account.trade_expert)

        print("\n========== BROKER SYMBOL SPECIFICATIONS ==========")

        for symbol in TEST_SYMBOLS:
            info = mt5.symbol_info(symbol)

            print(f"\n--- {symbol} ---")

            if info is None:
                print("Symbol unavailable:", mt5.last_error())
                continue

            print("Visible:", info.visible)
            print("Trade Mode:", info.trade_mode)
            print("Contract Size:", info.trade_contract_size)
            print("Digits:", info.digits)
            print("Point:", info.point)
            print("Tick Size:", info.trade_tick_size)
            print("Tick Value:", info.trade_tick_value)
            print("Tick Value Profit:", info.trade_tick_value_profit)
            print("Tick Value Loss:", info.trade_tick_value_loss)
            print("Minimum Lot:", info.volume_min)
            print("Maximum Lot:", info.volume_max)
            print("Lot Step:", info.volume_step)
            print("Stops Level:", info.trade_stops_level)
            print("Freeze Level:", info.trade_freeze_level)
            print("Filling Mode:", info.filling_mode)
            print("Calculation Mode:", info.trade_calc_mode)

        print("\nDiagnostic complete. No trades were placed.")

    finally:
        mt5.shutdown()


if __name__ == "__main__":
    main()
