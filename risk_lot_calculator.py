
import math
import MetaTrader5 as mt5


def calculate():
    if not mt5.initialize():
        print("MT5 connection failed:", mt5.last_error())
        return

    try:
        account = mt5.account_info()

        if account is None:
            print("Account information unavailable.")
            return

        print("\n========== RISK & LOT CALCULATOR ==========")
        print(f"Balance: ${account.balance:.2f}")
        print(f"Equity: ${account.equity:.2f}")
        print(f"Free Margin: ${account.margin_free:.2f}")

        symbol = input("\nSymbol (e.g. EURJPY): ").strip().upper()
        side = input("Direction (BUY/SELL): ").strip().upper()

        if side not in ("BUY", "SELL"):
            print("Invalid direction.")
            return

        info = mt5.symbol_info(symbol)

        if info is None:
            print("Symbol not found.")
            return

        if info.trade_mode != mt5.SYMBOL_TRADE_MODE_FULL:
            print("Symbol is not in full trading mode.")
            return

        entry = float(input("Planned Entry Price: "))
        sl = float(input("Stop Loss Price: "))
        tp = float(input("Take Profit Price: "))

        print("\nRisk options:")
        print("1. 0.5%")
        print("2. 1.0%")
        print("3. 2.0%")

        choice = input("Select risk (1/2/3): ").strip()
        risk_options = {"1": 0.5, "2": 1.0, "3": 2.0}

        if choice not in risk_options:
            print("Invalid risk selection.")
            return

        risk_percent = risk_options[choice]

        if entry <= 0 or sl <= 0 or tp <= 0:
            print("Prices must be greater than zero.")
            return

        if side == "BUY" and not (sl < entry < tp):
            print("BUY requires SL < Entry < TP.")
            return

        if side == "SELL" and not (tp < entry < sl):
            print("SELL requires TP < Entry < SL.")
            return

        tick = mt5.symbol_info_tick(symbol)

        if tick is None:
            print("Live price unavailable.")
            return

        current_price = tick.ask if side == "BUY" else tick.bid

        print(f"\nCurrent executable-side quote: {current_price}")
        print(f"Your planned entry: {entry}")

        if current_price <= 0:
            print("Invalid live quote.")
            return

        # Broker minimum stop-distance check
        min_distance = info.trade_stops_level * info.point
        stop_distance = abs(entry - sl)

        if stop_distance < min_distance:
            print("Stop Loss is closer than broker minimum distance.")
            return

        order_type = (
            mt5.ORDER_TYPE_BUY
            if side == "BUY"
            else mt5.ORDER_TYPE_SELL
        )

        risk_money = account.balance * risk_percent / 100

        # Ask MT5 for estimated loss on 1.0 lot
        one_lot_loss = mt5.order_calc_profit(
            order_type, symbol, 1.0, entry, sl
        )

        one_lot_profit = mt5.order_calc_profit(
            order_type, symbol, 1.0, entry, tp
        )

        if one_lot_loss is None or one_lot_profit is None:
            print("MT5 profit calculation failed:", mt5.last_error())
            return

        if one_lot_loss >= 0 or one_lot_profit <= 0:
            print("Invalid SL/TP profit calculation.")
            return

        loss_per_lot = abs(one_lot_loss)
        raw_volume = risk_money / loss_per_lot

        step = info.volume_step
        volume = math.floor((raw_volume + 1e-12) / step) * step

        precision = max(0, len(str(step).split(".")[-1].rstrip("0")))
        volume = round(volume, precision)

        print("\n========== CALCULATION ==========")
        print(f"Risk: {risk_percent}%")
        print(f"Risk budget: ${risk_money:.2f}")
        print(f"Estimated loss at 1 lot: ${loss_per_lot:.2f}")
        print(f"Calculated raw lot: {raw_volume:.5f}")

        if volume < info.volume_min:
            print("\nREJECTED: Required lot is below broker minimum.")
            print("Do not increase it automatically.")
            return

        if volume > info.volume_max:
            volume = info.volume_max

        estimated_loss = abs(
            mt5.order_calc_profit(order_type, symbol, volume, entry, sl)
        )

        estimated_profit = mt5.order_calc_profit(
            order_type, symbol, volume, entry, tp
        )

        estimated_margin = mt5.order_calc_margin(
            order_type, symbol, volume, current_price
        )

        if estimated_loss is None or estimated_profit is None:
            print("Final P/L calculation failed.")
            return

        print(f"Final lot size: {volume}")
        print(f"Estimated SL loss: ${estimated_loss:.2f}")
        print(f"Estimated TP profit: ${estimated_profit:.2f}")

        if estimated_margin is not None:
            print(f"Estimated required margin: ${estimated_margin:.2f}")

            if estimated_margin > account.margin_free:
                print("WARNING: Insufficient free margin.")
            else:
                print("Margin check: PASS")

        print("\nNo order was placed.")
        print("Calculations exclude possible slippage, gaps and other costs.")

    except ValueError:
        print("Invalid number entered. Please enter valid prices.")

    except Exception as error:
        print("Calculator error:", error)

    finally:
        mt5.shutdown()


if __name__ == "__main__":
    calculate()
