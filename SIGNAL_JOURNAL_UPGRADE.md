# Signal Journal upgrade

- Added a dashboard section to save current BUY/SELL scan results to a local JSON journal.
- Added GET `/api/journal`, POST action `record`, and POST action `update` for manual outcome/notes management.
- Research signal records are clearly distinguished from actual broker trades.
- No order execution was added.
- File storage: `signal_journal.json` in project folder; it is local and excluded from no secrets (entries contain prices and notes).

The browser UI supports saving and refreshing journal entries. Updating outcome/status currently requires calling the documented POST `update` API; a graphical editor is a future improvement.
