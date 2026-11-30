# M1 signal screen

The public UI intentionally contains only a symbol selector, one M1 signal, Entry, Stop Loss and Take Profit. The server uses `copy_rates_from_pos(..., start_pos=1, ...)` to exclude the open candle. A stale tick or insufficient history returns an error instead of fabricated levels.

Signal logic is deterministic and local; the AI provider is not involved. BUY/SELL levels use the current ask/bid as entry, ATR(14) × 1.2 for the stop distance and ATR(14) × 1.8 for the target distance. WAIT returns null levels. No order execution function exists in this minimal app.

This is not a guarantee of winning. One-minute strategies are sensitive to spread, slippage, latency, news spikes and broker execution. Demo-forward-test before any real-money use.
