# Integrated System Diagnostics Upgrade

System Diagnostics is now part of the dashboard. It runs read-only checks for core dependencies, required files, Python version, MT5 terminal initialization and AI key presence (never reveals the key).

Use the Diagnostics navigation section and click Run diagnostics. This is a local check only; it does not place or modify orders.

Validation performed for this package: Python syntax compilation of app.py and UI asset inclusion. Real MT5/Windows runtime validation is not available in this environment.
