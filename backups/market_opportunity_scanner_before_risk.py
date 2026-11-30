
import time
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
        "market": market,
    }, None


def scan_all_markets():
    print("\nConnecting to MT5...")

    if not connect():
        print("MT5 connection failed.")
        return

    try:
        symbols = get_live_symbols()

        if not symbols:
            print("No fresh tradable symbols found.")
            return

        print(f"\nFresh tradable symbols: {len(symbols)}")
        print("Scanning and calculating trade plans...")
        print("=" * 70)

        opportunities = []
        rejected = 0
        errors = 0
        start = time.time()

        for index, symbol in enumerate(symbols, 1):
            try:
                market = get_market_data(symbol)

                if not isinstance(market, dict):
                    errors += 1
                    continue

                result, reason = calculate_opportunity(market)

                if result:
                    result["symbol"] = symbol
                    opportunities.append(result)
                else:
                    rejected += 1

                if index % 20 == 0:
                    print(f"Scanned {index}/{len(symbols)}...")

            except Exception as error:
                errors += 1
                print(f"{symbol}: {error}")

        opportunities.sort(
            key=lambda x: abs(x["score"]),
            reverse=True
        )

        print("\n" + "=" * 70)
        print("TRADE PLAN REPORT")
        print("=" * 70)
        print("Symbols scanned:", len(symbols))
        print("Qualified plans:", len(opportunities))
        print("Filtered out:", rejected)
        print("Scan errors:", errors)
        print(f"Scan time: {time.time() - start:.1f} seconds")

        buys = sum(x["signal"] == "BUY" for x in opportunities)
        sells = sum(x["signal"] == "SELL" for x in opportunities)

        print("BUY:", buys, "| SELL:", sells)

        if not opportunities:
            print("\nNo opportunities passed the filters.")
            return

        print("\nTOP TRADE PLANS")
        print("-" * 70)

        for number, item in enumerate(opportunities[:TOP_RESULTS], 1):
            info = mt5.symbol_info(item["symbol"])
            digits = info.digits if info else 5

            print(f"\n{number}. {item['symbol']} - {item['signal']}")
            print(f"Alignment score: {item['score'] * 100:.1f}/100")
            print(f"Major timeframe confirmations: {item['confirmations']}/3")
            print(f"Entry:      {item['entry']:.{digits}f}")
            print(f"Stop Loss:  {item['stop_loss']:.{digits}f}")
            print(f"Take Profit:{item['take_profit']:.{digits}f}")
            print(f"M15 ATR:    {item['atr']:.{digits}f}")
            print(f"Spread:     {item['spread']:.{digits}f}")
            print(f"Spread/ATR: {item['spread_atr_percent']:.2f}%")

            print(
                "Timeframe scores: "
                + ", ".join(
                    f"{tf}={item['details'].get(tf, 0):g}"
                    for tf in TIMEFRAME_WEIGHTS
                )
            )

        print("\nSL/TP are preliminary ATR-based levels.")
        print("Lot size and broker stop-level validation are not yet included.")
        print("No trades were placed.")

    finally:
        mt5.shutdown()


if __name__ == "__main__":
    scan_all_markets()
