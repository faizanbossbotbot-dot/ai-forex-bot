# Strategy Consensus Upgrade

- Adds a dashboard panel and `POST /api/strategy-consensus` endpoint.
- Runs all six strategy modules in `strategies/` for M1, M5, M15, H1 and H4 using MT5 candle history.
- Each strategy uses its own completed-candle logic; the forming candle is excluded by the existing strategy modules.
- Per-timeframe consensus requires at least 3 directional votes and a strict BUY/SELL lead; otherwise it returns WAIT.
- Overall consensus is computed across available timeframe consensus results, also requiring at least 3 votes.
- Strategy exceptions are isolated and reported as WAIT/error for that strategy rather than aborting the full scan.
- This is research-only. It does not send, modify, or close broker orders and does not represent win probability.

## Validation

- `python -m compileall -q app.py strategy_runner.py strategies tests`
- `python -m pytest -q tests/test_strategy_runner.py` — 2 tests passed.
- Full Flask/MT5 dashboard runtime test was not possible in this build environment because Flask and the Windows MetaTrader5 terminal are unavailable. Run on the target Windows PC after installing `requirements.txt`, opening MT5, and logging into the demo account.
