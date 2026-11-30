from signal_review_gate import review_signal
import pytest

class TestGate:
 def test_buy_valid(self):
  r=review_signal({"signal":"BUY","entry":1.1,"sl":1.09,"tp":1.12},spread_points=10,risk_percent=.5,data_age_seconds=2)
  assert r["status"]=="APPROVED"
 def test_bad_buy_geometry(self):
  r=review_signal({"signal":"BUY","entry":1.1,"sl":1.11,"tp":1.12},spread_points=10,risk_percent=.5,data_age_seconds=2)
  assert r["status"]=="REJECTED"
 def test_missing_data_wait(self):
  r=review_signal({"signal":"SELL","entry":1.1,"sl":1.11,"tp":1.09},risk_percent=.5)
  assert r["status"]=="WAIT"
 def test_risk_cap(self):
  r=review_signal({"signal":"BUY","entry":1.1,"sl":1.09,"tp":1.12},spread_points=10,risk_percent=2,data_age_seconds=2)
  assert r["status"]=="REJECTED"

