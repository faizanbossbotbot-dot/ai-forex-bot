# Strategy Lab Upgrade

- Added selectable strategy analysis in the dashboard: all-strategy consensus or one selected strategy.
- Added EMA Pullback (EMA20/EMA50 trend with a closed-candle pullback/reclaim or rejection condition).
- The strategy runner still evaluates M1, M5, M15, H1 and H4 and excludes the currently forming candle inside each strategy.
- The strategy is research-only. It does not place, modify, or close orders. Signals are not win probabilities or guarantees.
- Existing AI Chat and Generate Signal / Analysis controls remain available in the dashboard.
