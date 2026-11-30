# Signal Journal CSV Backup
Added a dashboard link and `/api/journal/export.csv` endpoint to download the local research journal as CSV. Export uses a fixed column allowlist, skips malformed non-dict rows, sends `Cache-Control: no-store`, and neutralizes spreadsheet formula prefixes in untrusted text fields. This is a local research journal backup, not broker-confirmed trading history.
