
import time
import MetaTrader5 as mt5

from multi_timeframe import (
    connect,
    get_live_symbols,
    get_market_data,
    SCAN_INTERVAL
)

# Higher timeframes have greater influence
TIMEFRAME_WEIGHTS = {
    "M1": 0.5,
    "M5": 1.0,
    "M15": 2.0,
    "H1": 2.5,
    "H4": 2.0
}

MIN_SCORE = 0.35


def evaluate_signal(data):
    timeframes = data.get("timeframes", {})

    weighted_score = 0.0
    total_weight = 0.0
    details = []
    bullish = 0
    bearish = 0

    for timeframe, weight in TIMEFRAME_WEIGHTS.items():
        analysis = timeframes.get(timeframe)

        if not analysis or "error" in analysis:
            continue

        score = analysis.get("score")

        if score is None:
            continue

        try:
            score = float(score)
        except (TypeError, ValueError):
            continue

        # Normalize technical score to -1 through +1
        normalized = max(-1.0, min(1.0, score / 4.0))

        weighted_score += normalized * weight
        total_weight += weight

        if normalized > 0:
            bullish += 1
        elif normalized < 0:
            bearish += 1

        details.append(
            f"{timeframe}:{analysis.get('trend', 'UNKNOWN')}"
            f"(score={score:g})"
        )

    if total_weight == 0:
        return {
            "signal": "WAIT",
            "confidence": 0,
            "score": 0,
            "reason": "No usable timeframe analysis"
        }

    final_score = weighted_score / total_weight
    confidence = round(abs(final_score) * 100, 1)

    # Require M15 or H1 to support the direction
    m15 = timeframes.get("M15", {})
    h1 = timeframes.get("H1", {})

    m15_score = m15.get("score", 0) if "error" not in m15 else 0
    h1_score = h1.get("score", 0) if "error" not in h1 else 0

    if final_score >= MIN_SCORE and (m15_score > 0 or h1_score > 0):
        signal = "BUY"
        reason = "Bullish weighted multi-timeframe evidence"

    elif final_score <= -MIN_SCORE and (m15_score < 0 or h1_score < 0):
        signal = "SELL"
        reason = "Bearish weighted multi-timeframe evidence"

    else:
        signal = "WAIT"
        reason = "Evidence is weak or timeframes disagree"

    return {
        "signal": signal,
        "confidence": confidence,
        "score": round(final_score, 3),
        "reason": reason,
        "timeframe_details": details,
        "bullish_timeframes": bullish,
        "bearish_timeframes": bearish
    }


def scan_all_pairs():
    symbols = get_live_symbols()

    print("\nLIVE SYMBOLS FOUND:", len(symbols))
    print("\n========== RANKED SIGNAL SCANNER ==========")

    if not symbols:
        print("NO FRESH MARKET DATA")
        return

    results = []

    for index, symbol in enumerate(symbols, start=1):
        try:
            data = get_market_data(symbol)

            if data is None:
                continue

            evaluation = evaluate_signal(data)

            results.append({
                "symbol": symbol,
                "data": data,
                "evaluation": evaluation
            })

            print(
                f"[{index}/{len(symbols)}] {symbol}: "
                f"{evaluation['signal']} | "
                f"Confidence: {evaluation['confidence']}% | "
                f"Score: {evaluation['score']}"
            )

        except Exception as error:
            print(f"{symbol}: ANALYSIS ERROR | {error}")

    # Strongest directional setups first
    results.sort(
        key=lambda item: (
            item["evaluation"]["signal"] != "WAIT",
            item["evaluation"]["confidence"]
        ),
        reverse=True
    )

    buy_count = sum(
        item["evaluation"]["signal"] == "BUY"
        for item in results
    )

    sell_count = sum(
        item["evaluation"]["signal"] == "SELL"
        for item in results
    )

    wait_count = sum(
        item["evaluation"]["signal"] == "WAIT"
        for item in results
    )

    print("\n========== STRONGEST SETUPS ==========")

    for item in results[:15]:
        evaluation = item["evaluation"]
        data = item["data"]

        print("\n", "=" * 40)
        print("SYMBOL:", item["symbol"])
        print("SIGNAL:", evaluation["signal"])
        print("CONFIDENCE SCORE:", evaluation["confidence"], "%")
        print("WEIGHTED SCORE:", evaluation["score"])
        print("BID:", data["bid"])
        print("ASK:", data["ask"])
        print("SPREAD:", round(data["spread"], 8))
        print("REASON:", evaluation["reason"])
        print("TIMEFRAME EVIDENCE:", evaluation["timeframe_details"])

        # Show M15 trade estimates as reference only
        m15 = data["timeframes"].get("M15", {})

        if "error" not in m15:
            print("M15 ENTRY ESTIMATE:", m15.get("entry"))
            print("M15 STOP LOSS ESTIMATE:", m15.get("stop_loss"))
            print("M15 TAKE PROFIT ESTIMATE:", m15.get("take_profit"))

    print("\n========== SCAN SUMMARY ==========")
    print("BUY:", buy_count)
    print("SELL:", sell_count)
    print("WAIT:", wait_count)
    print("TOTAL ANALYZED:", len(results))
    print("NO ORDERS PLACED - SIGNAL ONLY")


def run_signal_engine():
    if not connect():
        return

    try:
        while True:
            start = time.monotonic()

            print("\n\n========== AI SIGNAL ENGINE ==========")
            scan_all_pairs()

            elapsed = time.monotonic() - start
            wait_time = max(0, SCAN_INTERVAL - elapsed)

            print(
                f"\nScan duration: {elapsed:.1f} seconds"
                f" | Next scan in {wait_time:.1f} seconds"
            )

            time.sleep(wait_time)

    except KeyboardInterrupt:
        print("\nSIGNAL ENGINE STOPPED")

    finally:
        mt5.shutdown()
        print("MT5 DISCONNECTED")


if __name__ == "__main__":
    run_signal_engine()
