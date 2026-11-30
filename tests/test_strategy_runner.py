import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from strategy_runner import consensus, analyze_frame


def test_consensus():
    assert consensus(['BUY','BUY','BUY','WAIT','SELL'])['signal'] == 'BUY'
    assert consensus(['SELL','SELL','SELL','WAIT','BUY'])['signal'] == 'SELL'
    assert consensus(['BUY','BUY','SELL','SELL','WAIT'])['signal'] == 'WAIT'
    assert consensus(['BUY','BUY'])['signal'] == 'WAIT'


def test_analyze_frame_captures_each_strategy():
    strategies = {
        'one': lambda df: {'signal':'BUY','reason':'test'},
        'two': lambda df: {'signal':'BUY','reason':'test'},
        'three': lambda df: {'signal':'BUY','reason':'test'},
        'broken': lambda df: (_ for _ in ()).throw(RuntimeError('expected')),
    }
    result = analyze_frame(object(), strategies)
    assert len(result['strategies']) == 4
    assert result['consensus']['signal'] == 'BUY'
    assert result['strategies'][-1]['error'] is True
