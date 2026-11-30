from types import SimpleNamespace
import pytest
from real_account_preflight import inspect

class FakeMT5:
    ACCOUNT_TRADE_MODE_DEMO = 0
    SYMBOL_TRADE_MODE_DISABLED = 0
    def __init__(self, demo=True, spread=10, allowed=True, initialized=True):
        self.demo, self.spread, self.allowed, self.initialized = demo, spread, allowed, initialized
        self.shutdown_called = False
    def initialize(self): return self.initialized
    def last_error(self): return (-1, 'test connection failure')
    def account_info(self): return SimpleNamespace(trade_mode=0 if self.demo else 1, trade_allowed=self.allowed)
    def symbol_info(self, symbol): return SimpleNamespace(point=0.0001, trade_mode=1, trade_stops_level=0)
    def symbol_info_tick(self, symbol): return SimpleNamespace(bid=1.1000, ask=1.1000+self.spread*0.0001, time=1)
    def shutdown(self): self.shutdown_called=True

def test_demo_preflight_passes_and_shuts_down():
    mt5=FakeMT5()
    result=inspect('EURUSD', mt5_module=mt5)
    assert result['ready'] is True
    assert result['order_sending'] is False
    assert mt5.shutdown_called

def test_real_account_is_not_marked_ready():
    result=inspect('EURUSD', mt5_module=FakeMT5(demo=False))
    assert result['ready'] is False

def test_spread_limit_fails():
    result=inspect('EURUSD', max_spread_points=5, mt5_module=FakeMT5(spread=10))
    assert result['ready'] is False

def test_initialization_failure_does_not_claim_ready():
    mt5=FakeMT5(initialized=False)
    result=inspect('EURUSD', mt5_module=mt5)
    assert result['ready'] is False
    assert not mt5.shutdown_called

@pytest.mark.parametrize('risk', [0, -1, 0.51, float('nan')])
def test_risk_input_is_bounded(risk):
    with pytest.raises(ValueError): inspect('EURUSD', risk_pct=risk, mt5_module=FakeMT5())

def test_empty_symbol_rejected():
    with pytest.raises(ValueError): inspect(' ', mt5_module=FakeMT5())
