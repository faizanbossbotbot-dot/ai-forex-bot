"""RSS headline normalization and freshness labeling. No trade recommendations."""
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from urllib.parse import urlparse
import hashlib

def normalize_items(items, *, now=None, max_age_hours=72, limit=40):
    now = now or datetime.now(timezone.utc)
    if now.tzinfo is None: now = now.replace(tzinfo=timezone.utc)
    now = now.astimezone(timezone.utc)
    out, seen = [], set()
    for raw in items or []:
        title = str(raw.get("title") or "").strip()
        link = str(raw.get("link") or "").strip()
        if not title: continue
        key = link.lower() or hashlib.sha256(title.lower().encode()).hexdigest()
        if key in seen: continue
        seen.add(key)
        published = str(raw.get("date") or "").strip()
        published_iso, age_hours, freshness = None, None, "unknown"
        try:
            dt = parsedate_to_datetime(published)
            if dt.tzinfo is None: dt = dt.replace(tzinfo=timezone.utc)
            dt = dt.astimezone(timezone.utc)
            age_hours = round((now-dt).total_seconds()/3600, 1)
            published_iso = dt.isoformat()
            freshness = "future_timestamp" if age_hours < -1 else ("fresh" if age_hours <= max_age_hours else "stale")
        except (TypeError, ValueError, OverflowError):
            pass
        source = str(raw.get("source") or "RSS")[:80]
        if link:
            try: source = urlparse(link).netloc or source
            except Exception: pass
        out.append({"title":title[:300],"link":link[:1000],"published":published_iso,
                    "published_raw":published[:120],"age_hours":age_hours,
                    "freshness":freshness,"source":source})
        if len(out) >= limit: break
    out.sort(key=lambda x: (x["published"] is not None, x["published"] or ""), reverse=True)
    return out
