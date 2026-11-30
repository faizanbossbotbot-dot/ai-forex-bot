"""Safe CSV export for local research signal journal entries."""
import csv
import io

FIELDS = ["id", "symbol", "signal", "entry", "sl", "tp", "alignment", "score", "reason", "recorded_at", "status", "outcome", "notes", "updated_at"]
FORMULA_FIELDS = {"id", "symbol", "signal", "reason", "status", "outcome", "notes"}

def to_csv(entries):
    if not isinstance(entries, list):
        raise ValueError("Journal entries must be a list")
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=FIELDS, extrasaction="ignore")
    writer.writeheader()
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        row = {key: entry.get(key, "") for key in FIELDS}
        for key in FORMULA_FIELDS:
            value = str(row.get(key, "") or "")
            if value.startswith(("=", "+", "-", "@", "\t", "\r")):
                row[key] = "\'" + value
        writer.writerow(row)
    return output.getvalue()
