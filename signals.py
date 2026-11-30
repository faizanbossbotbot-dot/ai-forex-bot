
from technical_analysis import analyze_candles
from market_data import connect, get_rates, mt5

def generate_signal(analysis):
    if "error" in analysis:
        return {"signal": "WAIT", "reason": analysis["error"]}

    score = 0
    reasons = []

    if analysis["trend"] == "BULLISH":
        score += 2
        reasons.append("Bullish EMA trend")
    elif analysis["trend"] == "BEARISH":
        score -= 2
        reasons.append("Bearish EMA trend")

    if analysis["rsi"] > 50:
        score += 1
        reasons.append("Positive RSI momentum")
    elif analysis["rsi"] < 50:
        score -= 1
        reasons.append("Negative RSI momentum")

    if analysis["macd"] > analysis["macd_signal"]:
        score += 1
        reasons.append("Bullish MACD")
    else:
        score -= 1
        reasons.append("Bearish MACD")

    if analysis["adx"] < 20:
        return {
            "signal": "WAIT",
            "score": score,
            "reason": "Trend strength is weak"
        }

    if score >= 3:
        signal = "BUY"
    elif score <= -3:
        signal = "SELL"
    else:
        signal = "WAIT"

    return {
        "signal": signal,
        "score": score,
        "reason": ", ".join(reasons)
    }

if __name__ == "__main__":
    if connect():
        symbol = "EURUSD"

        candles = get_rates(
            symbol,
            mt5.TIMEFRAME_M15,
            500
        )

        analysis = analyze_candles(candles)
        result = generate_signal(analysis)

        print("\n===== AI SIGNAL TEST =====")
        print("PAIR:", symbol)
        print("SIGNAL:", result["signal"])
        print("SCORE:", result.get("score"))
        print("REASON:", result["reason"])

        mt5.shutdown()