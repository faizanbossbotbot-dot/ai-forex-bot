# AI Research Engines - Added Stage

This addition provides a shared AI synthesis endpoint and a dashboard settings panel for an OpenAI-compatible API.

## Setup
1. Extract the project, open MT5 and log into a demo account if you want to use the existing MT5 tools.
2. Run `START_DASHBOARD.bat` and open `http://127.0.0.1:5000`.
3. In **AI Research**, configure an API key, model, and optionally a custom API base URL. The key is saved locally to `.env` and is never sent back to the browser after save.
4. Select an analysis engine and enter a topic/context. This endpoint synthesizes the information you provide; it does NOT browse the web or verify live information automatically.

## Engine labels
- Forex research: research synthesis only. The existing MT5 modules still provide broker data and signal logic separately.
- Binary options research: non-execution, cautionary research. No Quotex API/data connection or binary signal/expiry model is implemented.
- Sports analysis: synthesis only. No live sports data provider is connected.
- General research: generic synthesis.

## Provider integrations not implemented in this stage
Automatic web search/crawling, economic calendar, sports data feeds, Quotex feed/API, multi-agent orchestration, advanced backtests and MT5 order execution. Provider keys for search and sports can be stored for future integration, but are not used by this build.

## Security
- Keep `.env` private and do not upload/share it.
- Use API keys with limited permissions and monitor usage.
- Dashboard binds to `127.0.0.1` (local machine).
- AI output may be incorrect; no trades are executed by this addition.

This is an incremental prototype, not a finished autonomous trading system.
