import math
import pytest
from one_minute_signal import calculate_m1_signal


def rising_candles(n=100):
    rows=[]; price=1.0
    for i in range(n):
        old=price; price += (0.0002 if i % 3 != 2 else -0.00025)
        rows.append({'open':old,'high':max(old,price)+0.00008,'low':min(old,price)-0.00004,'close':price})
    return rows


def falling_candles(n=100):
    rows=[]; price=1.2
    for i in range(n):
        old=price; price -= (0.0002 if i % 3 != 2 else -0.00025)
        rows.append({'open':old,'high':max(old,price)+0.00004,'low':min(old,price)-0.00008,'close':price})
    return rows

def test_m1_buy_returns_only_entry_sl_tp():
    result=calculate_m1_signal('EURUSD',rising_candles(),1.12,1.1201,0.00001,5)
    assert result['signal']=='BUY'
    assert result['timeframe']=='M1'
    assert result['entry']==1.1201
    assert result['sl'] < result['entry'] < result['tp']
    assert set(result)=={'symbol','timeframe','signal','entry','sl','tp'}


def test_m1_sell_returns_correct_levels():
    result=calculate_m1_signal('EURUSD',falling_candles(),1.08,1.0801,0.00001,5)
    assert result['signal']=='SELL'
    assert result['tp'] < result['entry'] < result['sl']


def test_insufficient_data_rejected():
    with pytest.raises(ValueError):
        calculate_m1_signal('EURUSD',rising_candles(20),1.1,1.1001,0.00001,5)


def test_stale_quote_rejected():
    with pytest.raises(ValueError,match='stale'):
        calculate_m1_signal('EURUSD',rising_candles(),1.1,1.1001,0.00001,5,tick_time=10,now=100)


def test_wait_has_no_levels_for_flat_market():
    rows=[{'open':1.1,'high':1.1001,'low':1.0999,'close':1.1} for _ in range(100)]
    result=calculate_m1_signal('EURUSD',rows,1.1,1.1001,0.00001,5)
    assert result['signal']=='WAIT'
    assert result['entry'] is result['sl'] is result['tp'] is None
