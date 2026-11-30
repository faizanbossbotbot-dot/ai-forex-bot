# Market Data Quality Gate

The live multi-timeframe scanner now validates its complete market snapshot before running indicator analysis. It fails closed to `WAIT` when quotes are invalid, ticks are stale/future-dated, required timeframe history is incomplete, or broker-reported spread points exceed the configured cap.

- Module: `market_data_quality.py`
- Integrated in: `multi_timeframe.get_market_data`
- Result is exposed as `data_quality` per symbol.
- Current spread cap is a deliberately generous default of 1000 broker points and should be tuned per broker and asset class. A missing spread field does not trigger the spread cap; other checks still apply.
- Existing broker timestamp offset logic remains unchanged and must be validated against the user's broker server/DST.
- Research safeguard only. It does not place, modify, or close orders.
