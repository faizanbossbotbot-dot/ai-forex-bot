# AI Trading Intelligence — Consolidated QA Release

This is the single main project. It is a read-only trading research dashboard, not an autonomous trading robot.

## Integrated features

- Animated responsive Flask dashboard with market radar, strategy lab, research, backtests, journal, diagnostics and risk panels.
- AI chat through an OpenAI-compatible provider.
- Provider settings saved locally in `.env`; secret values are never returned to the browser. Writes are atomic, known setting names are allowlisted, blank secret fields preserve saved values, and the file is excluded from the release ZIP.
- Provider connection test with safe error messages.
- Compact Forex AI output: `SIGNAL`, `ENTRY`, `STOP LOSS`, `TAKE PROFIT`, `REASON`.
- Free DuckDuckGo public-web discovery for AI research and a separate source-results view. Search snippets are untrusted discovery leads, not proof or full article verification. AI prompts require independent evidence, counter-evidence and critical evaluation of trader/YouTuber claims.
- MT5 broker symbols, multi-timeframe analysis and seven selectable rule-based strategies.
- Strategy backtest/compare endpoint using historical MT5 candles, next-bar evaluation and explicit spread/slippage/commission assumptions.
- EMA backtest and chronological walk-forward research.
- Market-data quality checks, news freshness checks, local signal journal/CSV export, position-size preview, portfolio risk monitor and signal review gate.
- No order-send, modify or close functionality. Automation is forcibly OFF.

## Windows setup

1. Install 64-bit Python 3.12 and the MetaTrader 5 desktop terminal.
2. Extract this ZIP to a writable local folder.
3. Open MT5 and connect to a DEMO account. This dashboard only reads broker data; keep real trading disabled.
4. Run `START_DASHBOARD.bat`. It creates a virtual environment and installs dependencies.
5. Open `http://127.0.0.1:5000`.
6. Enter your provider key in Provider Settings and save. The key is written only to the local `.env` file. Do not upload or share `.env`.
7. Test the provider connection. Then check System Diagnostics and MT5 data quality before using research functions.

The Broker Readiness Preflight is a checklist only. It refuses to mark a non-demo account as ready, and no execution functions are included.

For manual setup:

```powershell
py -3.12 -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

## Research limitations / safety

- Public web results may be blocked, incomplete, stale or unavailable. Snippets alone do not verify a claim; full source reading and independent reproduction remain necessary.
- MT5 market data, symbols, history and account connectivity require the user's Windows terminal and broker. They cannot be certified from a non-Windows build environment.
- Strategy backtesting uses a simplified one-bar holding model with candle-close returns. It is not tick-accurate and does not model swaps, latency, market impact or variable intrabar spread. EMA backtesting has similar modelling limitations.
- Walk-forward validation is fixed-parameter chronological evaluation, not proof of robustness or a substitute for out-of-sample demo testing.
- Journal outcomes are manually recorded and are not automatically reconciled with broker executions.
- No Quotex feed, binary execution, economic calendar, verified full-article fact-checking or real order execution is implemented.
- AI output is not financial advice and has no guaranteed accuracy or return.

## Test status

The release includes deterministic unit tests for web-result parsing, settings persistence/security, strategy runner/consensus, strategy backtest arithmetic, walk-forward logic, market-data quality, journal and news freshness. Synthetic candles are used only as unit-test fixtures, never presented as live market data.

Run tests on Windows after installing the development requirements:

```powershell
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

MT5-dependent integration tests require an installed Windows MetaTrader5 package and a running terminal with a demo broker connection. Live AI provider tests require a locally configured key and network access. Those are not claimed as passed by this package build.
