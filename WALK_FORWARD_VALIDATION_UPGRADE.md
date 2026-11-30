# Walk-forward validation upgrade

Added `POST /api/walk-forward` and `walk_forward_engine.py`.

- Fetches up to 10,000 MT5 bars for the selected symbol/timeframe.
- Evaluates fixed EMA parameters over 2–10 consecutive chronological holdout folds, excluding the initial EMA warm-up.
- EMA signals are causal and positions are shifted one bar.
- Applies historical spread when supplied, plus slippage and commission assumptions.
- Reports each fold's return, drawdown, position changes and Sharpe proxy, plus positive-fold count and mean fold return.

This is a fixed-parameter chronological robustness check, not parameter optimization. It does not model swaps, tick-level fills, lot sizing, market impact or guaranteed future performance. Missing historical spread is treated as zero and explicitly disclosed. Research only; no trading orders.
