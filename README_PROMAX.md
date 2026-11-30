# AI Trading Intelligence — One-Minute Signal Build

This release keeps the project backend modules but presents a deliberately minimal public screen:

- Select one broker symbol.
- Request one M1 signal: BUY, SELL, or WAIT.
- Show only Entry, Stop Loss, and Take Profit as price levels.
- No account balance/equity, account identity, strategy controls, AI settings, or research panels are shown in the public page.
- No trade is placed, modified, or closed.

## Run on Windows
1. Extract the ZIP.
2. Open MetaTrader 5 and log in to a demo account first.
3. Run `START_DASHBOARD.bat`.
4. Open `http://127.0.0.1:5000` in the browser.
5. Select a broker symbol and click **GET SIGNAL**.

## Signal rules
- Uses MT5 M1 candles only; the currently forming candle is excluded.
- Requires at least 40 completed candles and a fresh broker quote (no older than 60 seconds).
- Direction requires EMA 9/21 alignment, close/momentum agreement, and RSI confirmation.
- Stop Loss uses 1.2 × ATR(14); Take Profit uses 1.8 × ATR(14), approximately 1:1.5 planned reward/risk before costs.
- If the conditions are not aligned, the result is WAIT and the three price levels remain blank.
- This is a technical rule-based signal, not a guarantee or a calibrated probability of profit. M1 is noisy; test on a demo account.

## Private API key setup
The M1 technical signal does **not** need an AI API key. For optional future AI features, follow `API_KEY_SETUP.md`. Keep the key in the server-side `.env` file or hosting provider's private Environment Variables. There is no API-key field in the dashboard and no public endpoint that returns secrets. Never commit or upload `.env`.

## Hosting / privacy
The application must run on a computer/server that has the MT5 terminal and broker connection. A public hosted copy requires MT5 to run on that server; it cannot read the MT5 terminal installed on your personal PC automatically. Visitors can see the signal levels that the page intentionally publishes, but this minimal app does not expose account balance, equity, account IDs, or API keys.

For internet-facing hosting, use a production WSGI server, HTTPS, access controls/rate limits, and a server firewall. The included `app.py` development server binds to localhost by default.
