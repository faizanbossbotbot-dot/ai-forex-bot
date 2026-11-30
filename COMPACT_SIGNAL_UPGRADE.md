# Compact Forex Signal Output

The Forex option in AI Research now requests a compact signal card rather than a long essay:

- SIGNAL: BUY / SELL / WAIT
- ENTRY, STOP LOSS, TAKE PROFIT
- CONFIDENCE: LOW / MEDIUM (not a win-rate probability)
- one-line reason and invalidation condition
- data provenance / timestamp

The AI is instructed to return WAIT and mark levels NOT AVAILABLE when a verified MT5 snapshot or defensible levels are missing. This endpoint does not browse the internet; it only analyzes supplied context and the optional MT5 snapshot added by the dashboard route. It never places or modifies orders.

Validation: compileall passed; focused test suite passed (20 tests). Full pytest collection is blocked in this environment because Flask and MetaTrader5 are not installed; live provider and MT5 checks remain unverified.
