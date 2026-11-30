# News freshness upgrade
/api/news now deduplicates RSS items, normalizes publication times to UTC, labels each item fresh/stale/unknown/future_timestamp, reports per-feed errors, and avoids presenting unknown timestamps as fresh. Fresh means within 72 hours by default. This is headline aggregation only, not an economic calendar or verified event-impact feed.
