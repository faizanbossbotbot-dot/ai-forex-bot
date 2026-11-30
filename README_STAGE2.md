# AI Trading Intelligence — Stage 2 (Forex MT5 context integration)

This is an incremental upgrade of the supplied Stage ZIP, not a finished autonomous trading product.

## What changed in Stage 2
- Fixed `.env` loading so saved provider settings override stale process environment values (`override=True` / explicit fallback assignment).
- Forex AI Research now accepts an optional MT5 symbol. When provided, the backend attempts to obtain the current MT5 multi-timeframe analysis snapshot and tick timestamp, then passes that snapshot to the AI provider as context.
- Added server-side validation for research engine and bounded topic/context/symbol input sizes.
- Dashboard includes an optional MT5 symbol field for Forex research.

## What is still not implemented
- No MT5 Expert Advisor and no order placement. Execution remains locked OFF.
- No live Quotex/Binary feed or binary execution integration.
- No live sports provider feed.
- No automated web search, economic calendar, or verified news-to-signal pipeline. RSS headlines are not a calendar.
- The existing backtest is a toy EMA direction proxy; it is not a validated performance report.
- Existing technical/pattern logic is heuristic and not a calibrated win-probability model.

## Setup
1. Extract the ZIP to a normal writable folder.
2. Install Python 3.12 (64-bit) and MetaTrader 5 desktop terminal.
3. Open and log into an MT5 demo account; keep Algo Trading disabled because this release does not need order permissions.
4. In the extracted folder run `python -m venv venv`, then `venv\\Scripts\\activate`, then `pip install -r requirements.txt`.
5. Run `START_DASHBOARD.bat` (or `python app.py`) and open `http://127.0.0.1:5000`.
6. Save your AI provider key in dashboard settings. Keys are written to the local `.env`; never share that file or the ZIP after adding secrets.
7. For live Forex context, select Forex Research, enter a research question, enter an MT5 symbol such as EURUSD, and generate analysis. Without a valid MT5 connection the response should state that live context is unavailable.

## Validation performed for this package
- Python syntax compilation for all top-level `.py` files.
- Static checks for the new settings override and optional Forex MT5 context path.
- This environment does not have the user's Windows MT5 terminal or broker session, so end-to-end MT5/API integration has not been re-tested here.

## Risk
AI output is research assistance, not a trade instruction. Demo-test and independently verify every input. No profit or accuracy guarantee.
