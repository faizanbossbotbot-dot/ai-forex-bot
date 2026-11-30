# Consolidated QA Release Audit — 2026-11-30

## Latest user-requested changes
- Replaced the public dashboard with a minimal M1-only signal page: symbol selector, BUY/SELL/WAIT, Entry, Stop Loss, Take Profit.
- Added a standalone deterministic M1 signal calculator using completed MT5 candles only, EMA 9/21, RSI(14), ATR(14), fresh quote validation, and WAIT on insufficient/conflicting data.
- Public Flask app now exposes only `/`, `/api/symbols`, and `/api/one-minute-signal`. Removed public AI-key settings/test routes and the previous account-status endpoint that returned balance/equity.
- API keys are not needed for the M1 signal. Optional AI keys are documented for server-side `.env` / hosting secrets only; no key form is present in the dashboard. `.env` remains ignored and no `.env` is shipped.
- No order-send, order-modify, or close-position endpoint is exposed by the minimal app.

## Verification in this build environment
- `python -m pytest -q`: **52 passed, 5 skipped**.
- `python -m compileall -q -f .`: must be run on release packaging (see below).
- `node --check static/app.js`: must be run on release packaging (see below).
- New M1 tests cover BUY/SELL level direction, exact response fields, WAIT levels, insufficient candle history, and stale quote rejection.

## Not verified here
- Flask and MetaTrader5 packages are not installed in the build environment; therefore the Flask route smoke tests are skipped and no actual Windows MT5 terminal/broker connection can be exercised here.
- Real broker symbol naming, quotes, spread, M1 history and live tick freshness must be verified on the user's Windows PC with MT5 open and connected to a demo account.
- No profitability claim is made. Demo forward testing and broker-specific spread/slippage validation remain necessary.

## Important limitations
- M1 signal is rule-based, not AI-predicted and not a calibrated probability.
- It uses closed one-minute candles and current bid/ask for indicative entry; live fills may differ.
- ATR stop/target levels do not model gaps, commissions, slippage, swaps, latency or intra-candle path.
- WAIT is a valid result; no levels are emitted unless a setup passes the rule filters.
