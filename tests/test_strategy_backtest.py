import numpy as np
import pytest
from strategy_backtest import run_strategy_backtest

def candles(n=500):
    # Deterministic synthetic fixture for arithmetic/unit coverage only.
    close=1.10+np.arange(n)*0.0001+np.sin(np.arange(n)/7)*0.001
    return [{'open':float(c-0.00005),'high':float(c+0.0003),'low':float(c-0.0003),'close':float(c),'spread':12} for c in close]

def test_strategy_backtest_compares_selected_strategies():
    result=run_strategy_backtest(candles(),strategy_names=['trend_following','ema_pullback'],point=0.00001)
    assert {x['strategy'] for x in result['comparison']}=={'trend_following','ema_pullback'}
    assert all(x['bars_tested']>0 for x in result['comparison'])

def test_costs_do_not_improve_results_for_same_strategy():
    rates=candles()
    free=run_strategy_backtest(rates,strategy_names=['trend_following'])['comparison'][0]
    costly=run_strategy_backtest(rates,strategy_names=['trend_following'],slippage_points=10,commission_pct_per_side=0.01)['comparison'][0]
    assert costly['net_return_pct']<=free['net_return_pct']

def test_invalid_strategy_rejected():
    with pytest.raises(ValueError): run_strategy_backtest(candles(),strategy_names=['not-a-strategy'])
