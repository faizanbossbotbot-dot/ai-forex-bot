from market_data_quality import validate_market_data

GOOD = {tf: [1] * 220 for tf in ("M1", "M5", "M15", "H1", "H4")}

def test_valid_snapshot_passes():
    r = validate_market_data(bid=1.1, ask=1.1001, tick_age_seconds=2, candles_by_tf=GOOD)
    assert r["ok"] and r["status"] == "PASS"

def test_stale_tick_fails_closed():
    r = validate_market_data(bid=1.1, ask=1.1001, tick_age_seconds=45, candles_by_tf=GOOD)
    assert not r["ok"] and any("Stale tick" in x for x in r["reasons"])

def test_missing_timeframe_fails_closed():
    r = validate_market_data(bid=1.1, ask=1.1001, tick_age_seconds=2, candles_by_tf={"M1": [1]*220})
    assert not r["ok"] and any("H4" in x for x in r["reasons"])

def test_invalid_quote_fails_closed():
    r = validate_market_data(bid=1.2, ask=1.1, tick_age_seconds=2, candles_by_tf=GOOD)
    assert not r["ok"] and any("Ask is below bid" in x for x in r["reasons"])

def test_wide_spread_fails_closed():
    r = validate_market_data(bid=1.1, ask=1.1001, tick_age_seconds=2, candles_by_tf=GOOD, spread_points=1500)
    assert not r["ok"] and any("Spread too wide" in x for x in r["reasons"])
