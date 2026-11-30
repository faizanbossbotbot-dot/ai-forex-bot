from journal_analytics import summarize

def test_empty():
    r=summarize([])
    assert r['total_signals']==0 and r['win_rate_pct'] is None

def test_manual_outcomes_only():
    rows=[{'symbol':'EURUSD','status':'CLOSED','outcome':'WIN'},
          {'symbol':'EURUSD','status':'CLOSED','outcome':'LOSS'},
          {'symbol':'GBPUSD','status':'CLOSED','outcome':'BREAKEVEN'},
          {'symbol':'USDJPY','status':'OPEN','outcome':None},
          {'symbol':'XAUUSD','status':'CLOSED','outcome':'UNASSESSED'}]
    r=summarize(rows)
    assert r['reviewed_closed']==3 and r['open_signals']==1
    assert r['win_rate_pct']==50.0
    assert r['by_symbol']['EURUSD']['win_rate_pct']==50.0
    assert r['by_symbol']['GBPUSD']['win_rate_pct'] is None
