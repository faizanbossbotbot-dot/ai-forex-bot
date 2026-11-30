
import MetaTrader5 as mt5

from multi_timeframe import (
    connect,
    get_live_symbols,
    get_market_data
)

from signal_engine import evaluate_signal


def show_pair_menu(symbols):
    print("\n========== SELECT YOUR TRADING PAIR ==========")

    for number, symbol in enumerate(symbols, start=1):
        print(f"{number}. {symbol}")

    print("\nPair ka number ya naam enter karo.")
    choice = input("SELECT PAIR: ").strip()

    if choice.isdigit():
        index = int(choice) - 1

        if 0 <= index < len(symbols):
            return symbols[index]

    for symbol in symbols:
        if choice.upper() == symbol.upper():
            return symbol

    return None


def analyze_selected_pair(symbol):
    print("\n======================================")
    print("SCANNING SELECTED PAIR:", symbol)
    print("======================================")

    data = get_market_data(symbol)

    if data is None:
        print("ERROR: Fresh market data available nahi hai.")
        return

    result = evaluate_signal(data)

    print("\n========== LIVE MARKET DATA ==========")
    print("PAIR:", symbol)
    print("BID:", data["bid"])
    print("ASK:", data["ask"])
    print("SPREAD:", data["spread"])
    print("TICK AGE:", data["tick_age"], "seconds")

    print("\n========== TIMEFRAME ANALYSIS ==========")

    for timeframe, analysis in data["timeframes"].items():
        print("\n---", timeframe, "---")

        if "error" in analysis:
            print("SIGNAL: WAIT")
            print("REASON:", analysis["error"])
            continue

        print("SIGNAL:", analysis["signal"])
        print("TREND:", analysis["trend"])
        print("SCORE:", analysis["score"])
        print("RSI:", analysis["rsi"])
        print("ADX:", analysis["adx"])
        print("ENTRY:", analysis["entry"])
        print("STOP LOSS:", analysis["stop_loss"])
        print("TAKE PROFIT:", analysis["take_profit"])
        print("REASON:", analysis["reason"])

    print("\n========== FINAL SIGNAL ==========")
    print("PAIR:", symbol)
    print("SIGNAL:", result["signal"])
    print("CONFIDENCE SCORE:", result["confidence"], "%")
    print("WEIGHTED SCORE:", result["score"])
    print("REASON:", result["reason"])

    print("\nTIMEFRAME EVIDENCE:")
    for detail in result.get("timeframe_details", []):
        print("-", detail)

    print(
        "\nBULLISH TIMEFRAMES:",
        result.get("bullish_timeframes", 0)
    )
    print(
        "BEARISH TIMEFRAMES:",
        result.get("bearish_timeframes", 0)
    )

    print("\nNO TRADE PLACED - SIGNAL ONLY")
    print("Confidence score is an indicator score,")
    print("not a guaranteed win probability.")


def main():
    if not connect():
        return

    try:
        symbols = get_live_symbols()

        if not symbols:
            print("No live trading pairs available.")
            return

        print("\nLIVE PAIRS FOUND:", len(symbols))

        selected = show_pair_menu(symbols)

        if selected is None:
            print("Invalid pair selection. Please try again.")
            return

        analyze_selected_pair(selected)

    except KeyboardInterrupt:
        print("\nSCANNING CANCELLED")

    except Exception as error:
        print("ERROR:", error)

    finally:
        mt5.shutdown()
        print("\nMT5 DISCONNECTED")


if __name__ == "__main__":
    main()
