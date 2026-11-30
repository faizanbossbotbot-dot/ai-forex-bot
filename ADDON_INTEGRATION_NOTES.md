# Uploaded addon review

The uploaded archive included several older, overlapping build folders and patch-only modules. Compatible, safe additions were merged into the single project where appropriate. The MT5 broker readiness preflight is now integrated as `real_account_preflight.py`, `POST /api/real-account-preflight`, and a dashboard panel.

The following patch ideas were deliberately not copied as-is:

- `risk_guard.py` and `trade_journal.py`: the sample risk guard stores state only in memory and has no durable reconciliation with broker positions or closed fills. The main application has no order-entry path, so presenting this as an enforced execution guard would be misleading. Existing signal review, position-size preview, portfolio risk monitor and manual research journal remain the active read-only controls.
- `research_sources.py`: the project already has RSS headline aggregation with UTC freshness labels and per-feed error reporting. The uploaded variant duplicates those feeds and adds no verified full-article evidence.
- `system_diagnostics.py`: the dashboard already exposes diagnostics; the main endpoint was hardened to close an initialized MT5 session in `finally` and now checks the new preflight module.
- `autonomous_demo.py` and repeated `autonomous_build`, `backtest`, and `consolidated_work` directories: these are older parallel project copies, not compatible plug-ins. They were not merged over the tested main application.
- `ai_research_brain/ai_research.py`: the uploaded file is a replacement draft and its stated scope depends on externally supplied source context; replacing the current research module would discard the integrated public-web discovery flow.

No API key, `.env`, broker account identifier, or live order capability is added.
