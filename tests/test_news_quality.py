import unittest
from datetime import datetime, timezone, timedelta
from news_quality import normalize_items
class NewsQualityTests(unittest.TestCase):
 def test_fresh_and_stale(self):
  now=datetime(2026,1,2,tzinfo=timezone.utc)
  rows=normalize_items([{'title':'fresh','date':'Fri, 02 Jan 2026 00:00:00 GMT'},{'title':'old','date':'Mon, 29 Dec 2025 00:00:00 GMT'}],now=now)
  self.assertEqual(rows[0]['freshness'],'fresh'); self.assertEqual(rows[1]['freshness'],'stale')
 def test_unknown_date_not_fresh(self):
  self.assertEqual(normalize_items([{'title':'x','date':'bad'}])[0]['freshness'],'unknown')
 def test_dedupe_and_future(self):
  now=datetime(2026,1,1,tzinfo=timezone.utc)
  rows=normalize_items([{'title':'x','link':'https://a/x','date':'Fri, 02 Jan 2026 00:00:00 GMT'},{'title':'dup','link':'https://a/x'}],now=now)
  self.assertEqual(len(rows),1); self.assertEqual(rows[0]['freshness'],'future_timestamp')
if __name__=='__main__': unittest.main()
