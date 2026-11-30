
import time
import math
from collections import Counter

import MetaTrader5 as mt5
from multi_timeframe import connect, get_live_symbols, get_market_data


TIMEFRAME_WEIGHTS = {
    "M1": 0.5,
    "M5": 1.0,
    "M15": 2.0,
    "H1": 2.5,
    "H4": 2.0,
}

MIN_SIGNAL_SCORE = 0.35
MAX_TICK_AGE = 30
MAX_SPREAD_ATR_RATIO = 0.10
ATR_SL_MULTIPLIER = 1.5
ATR_TP_MULTIPLIER = 3.0
TOP_RESULTS = 15

RISK_OPTIONS = {
    "1": 0.5,
    "2": 1.0,
    "3": 2.0,
}


def calculate_opportunity(market):
    timeframes = market.get("timeframes", {})

    bid = market.get("bid")
    ask = market.get("ask")
    tick_age = market.get("tick_age")

    if bid is None or ask is None or ask <= bid:
        return None, "Invalid quote"

    if tick_age is None or tick_age < -5 or tick_age > MAX_TICK_AGE:
        return None, "Stale quote"

    m15 = timeframes.get("M15", {})
    atr = m15.get("atr")

    if atr is None or atr <= 0:
        return None, "Missing M15 ATR"

    spread = ask - bid
    spread_ratio = spread / atr

    if spread_ratio > MAX_SPREAD_ATR_RATIO:
        return None, "Spread too high"

    weighted_score = 0
    total_weight = 0
    details = {}

    for tf, weight in TIMEFRAME_WEIGHTS.items():
        info = timeframes.get(tf)

        if not isinstance(info, dict):
            continue

        try:
            score = float(info.get("score", 0))
        except (TypeError, ValueError):
            continue

        weighted_score += max(-1, min(1, score / 4)) * weight
        total_weight += weight
        details[tf] = score

    if total_weight == 0:
        return None, "No timeframe scores"

    final_score = weighted_score / total_weight
    major = ("M15", "H1", "H4")

    if final_score >= MIN_SIGNAL_SCORE:
        direction = "BUY"
        confirmations = sum(details.get(tf, 0) > 0 for tf in major)
        entry = ask
        stop_loss = entry - ATR_SL_MULTIPLIER * atr
        take_profit = entry + ATR_TP_MULTIPLIER * atr

    elif final_score <= -MIN_SIGNAL_SCORE:
        direction = "SELL"
        confirmations = sum(details.get(tf, 0) < 0 for tf in major)
        entry = bid
        stop_loss = entry + ATR_SL_MULTIPLIER * atr
        take_profit = entry - ATR_TP_MULTIPLIER * atr

    else:
        return None, "Weak alignment"

    if confirmations < 2:
        return None, "Insufficient major timeframe confirmation"

    return {
        "signal": direction,
        "score": final_score,
        "confirmations": confirmations,
        "details": details,
        "entry": entry,
        "stop_loss": stop_loss,
        "take_profit": take_profit,
        "atr": atr,
        "spread": spread,
        "spread_atr_percent": spread_ratio * 100,
    }, None


def calculate_position_size(symbol, item, risk_percent, account):
    info = mt5.symbol_info(symbol)

    if info is None:
        return None, "Symbol specifications unavailable"

    if info.trade_mode != mt5.SYMBOL_TRADE_MODE_FULL:
        return None, "Symbol is not in full trading mode"

    entry = round(item["entry"], info.digits)
    sl = round(item["stop_loss"], info.digits)
    tp = round(item["take_profit"], info.digits)

    direction = item["signal"]

    if direction == "BUY":
        order_type = mt5.ORDER_TYPE_BUY

        if not sl < entry < tp:
            return None, "Invalid BUY price levels"

    else:
        order_type = mt5.ORDER_TYPE_SELL

        if not tp < entry < sl:
            return None, "Invalid SELL price levels"

    min_distance = info.trade_stops_level * info.point

    if abs(entry - sl) < min_distance:
        return None, "Stop Loss below broker minimum distance"

    risk_money = account.equity * risk_percent / 100

    one_lot_loss = mt5.order_calc_profit(
        order_type, symbol, 1.0, entry, sl
    )

    one_lot_profit = mt5.order_calc_profit(
        order_type, symbol, 1.0, entry, tp
    )

    if one_lot_loss is None or one_lot_profit is None:
        return None, f"MT5 calculation failed: {mt5.last_error()}"

    if one_lot_loss >= 0 or one_lot_profit <= 0:
        return None, "Invalid calculated SL/TP"

    raw_volume = risk_money / abs(one_lot_loss)

    step = info.volume_step

    if step <= 0:
        return None, "Invalid broker lot step"

    volume = math.floor((raw_volume + 1e-12) / step) * step

    precision = max(
        0,
        len(str(step).split(".")[-1].rstrip("0"))
    )

    volume = round(volume, precision)

    if volume < info.volume_min:
        return None, (
            f"Calculated lot below minimum "
            f"({volume} < {info.volume_min})"
        )

    if volume > info.volume_max:
        volume = info.volume_max

    estimated_loss = mt5.order_calc_profit(
        order_type, symbol, volume, entry, sl
    )

    estimated_profit = mt5.order_calc_profit(
        order_type, symbol, volume, entry, tp
    )

    estimated_margin = mt5.order_calc_margin(
        order_type, symbol, volume, entry
    )

    if estimated_loss is None or estimated_profit is None:
        return None, "Final P/L calculation failed"

    if estimated_margin is None:
        return None, "Margin calculation unavailable"

    if estimated_margin > account.margin_free:
        return None, "Insufficient free margin"

    return {
        "entry": entry,
        "sl": sl,
        "tp": tp,
        "lot": volume,
        "risk_percent": risk_percent,
        "risk_budget": risk_money,
        "estimated_loss": abs(estimated_loss),
        "estimated_profit": estimated_profit,
        "estimated_margin": estimated_margin,
        "risk_reward": abs(estimated_profit / estimated_loss),
    }, None


def scan_all_markets():
    print("\nConnecting to MT5...")

    if not connect():
        print("MT5 connection failed.")
        return

    try:
        account = mt5.account_info()

        if account is None:
            print("Account information unavailable.")
            return

        symbols = get_live_symbols()

        if not symbols:
            print("No fresh tradable symbols found.")
            return

        print(f"\nFresh tradable symbols: {len(symbols)}")
        print("Scanning market opportunities...")
        print("=" * 70)

        opportunities = []
        rejection_reasons = Counter()
        error_symbols = []

        start = time.time()

        for index, symbol in enumerate(symbols, 1):
            try:
                market = get_market_data(symbol)

                if not isinstance(market, dict):
                    error_symbols.append(
                        (symbol, "Market data unavailable")
                    )
                    continue

                result, reason = calculate_opportunity(market)

                if result:
                    result["symbol"] = symbol
                    opportunities.append(result)
                else:
                    rejection_reasons[reason or "Unknown"] += 1

                if index % 20 == 0:
                    print(f"Scanned {index}/{len(symbols)}...")

            except Exception as error:
                error_symbols.append((symbol, str(error)))

        opportunities.sort(
            key=lambda x: abs(x["score"]),
            reverse=True
        )

        print("\n" + "=" * 70)
        print("MARKET SCAN REPORT")
        print("=" * 70)

        print("Balance:", account.balance, account.currency)
        print("Equity:", account.equity, account.currency)
        print("Symbols scanned:", len(symbols))
        print("Qualified signals:", len(opportunities))
        print("Filtered out:", sum(rejection_reasons.values()))
        print("Scan errors:", len(error_symbols))
        print(f"Scan time: {time.time() - start:.1f} seconds")

        buys = sum(x["signal"] == "BUY" for x in opportunities)
        sells = sum(x["signal"] == "SELL" for x in opportunities)

        print("BUY:", buys, "| SELL:", sells)

        print("\nREJECTION REASONS:")

        if rejection_reasons:
            for reason, count in rejection_reasons.most_common():
                print(f"{reason}: {count}")
        else:
            print("None")

        print("\nERROR SYMBOLS:")

        if error_symbols:
            for symbol, error in error_symbols:
                print(f"{symbol}: {error}")
        else:
            print("None")

        if not opportunities:
            print("\nNo opportunities passed the filters.")
            print("No trades were placed.")
            return

        print("\nChoose risk:")
        print("1. 0.5%")
        print("2. 1.0%")
        print("3. 2.0%")

        choice = input("Select risk (1/2/3): ").strip()

        if choice not in RISK_OPTIONS:
            print("Invalid selection.")
            return

        risk_percent = RISK_OPTIONS[choice]

        print(f"\nSelected risk: {risk_percent}%")
        print(
            f"Risk budget: "
            f"{account.equity * risk_percent / 100:.2f} "
            f"{account.currency}"
        )

        print("\n" + "=" * 70)
        print("AUTOMATIC TRADE PLAN & LOT CALCULATIONS")
        print("=" * 70)

        calculated = 0
        skipped = 0

        for number, item in enumerate(opportunities[:TOP_RESULTS], 1):
            symbol = item["symbol"]

            plan, reason = calculate_position_size(
                symbol, item, risk_percent, account
            )

            info = mt5.symbol_info(symbol)
            digits = info.digits if info else 5

            print(f"\n{number}. {symbol} - {item['signal']}")
            print(f"Alignment: {item['score'] * 100:.1f}/100")
            print(f"Major confirmations: {item['confirmations']}/3")

            if plan is None:
                skipped += 1
                print("Lot calculation: SKIPPED")
                print("Reason:", reason)
                continue

            calculated += 1

            print(f"Entry:       {plan['entry']:.{digits}f}")
            print(f"Stop Loss:   {plan['sl']:.{digits}f}")
            print(f"Take Profit: {plan['tp']:.{digits}f}")
            print(f"Lot size:    {plan['lot']}")
            print(
                f"Estimated SL loss: "
                f"{plan['estimated_loss']:.2f} {account.currency}"
            )
            print(
                f"Estimated TP profit: "
                f"{plan['estimated_profit']:.2f} {account.currency}"
            )
            print(
                f"Estimated margin: "
                f"{plan['estimated_margin']:.2f} {account.currency}"
            )
            print(f"Risk/Reward: 1:{plan['risk_reward']:.2f}")
            print(
                f"Spread/ATR: {item['spread_atr_percent']:.2f}%"
            )

            print(
                "Timeframe scores: "
                + ", ".join(
                    f"{tf}={item['details'].get(tf, 0):g}"
                    for tf in TIMEFRAME_WEIGHTS
                )
            )

        print("\n" + "=" * 70)
        print("CALCULATION SUMMARY")
        print("=" * 70)
        print("Plans calculated:", calculated)
        print("Plans skipped:", skipped)
        print("No orders were placed.")
        print("P/L estimates exclude possible slippage, gaps and costs.")

    finally:
        mt5.shutdown()


if __name__ == "__main__":
    scan_all_markets()
