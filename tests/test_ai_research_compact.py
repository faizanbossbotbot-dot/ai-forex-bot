import ai_research

class FakeResponse:
    status_code = 200
    def raise_for_status(self): pass
    def json(self):
        return {'choices': [{'message': {'content': 'SIGNAL: WAIT\nENTRY: NOT AVAILABLE'}}]}

def test_forex_research_uses_compact_signal_prompt(monkeypatch):
    monkeypatch.setattr(ai_research, 'load_config', lambda: None)
    monkeypatch.setenv('AI_API_KEY', 'test-secret')
    monkeypatch.setenv('AI_BASE_URL', 'https://example.test/v1')
    monkeypatch.setenv('AI_MODEL', 'test-model')
    captured = {}
    def fake_post(url, **kwargs):
        captured['url'] = url
        captured['payload'] = kwargs['json']
        return FakeResponse()
    monkeypatch.setattr(ai_research.requests, 'post', fake_post)
    result = ai_research.synthesize('EURUSD', 'No verified snapshot', 'forex')
    assert result['format'] == 'compact_signal'
    assert 'SIGNAL: BUY / SELL / WAIT' in captured['payload']['messages'][0]['content']
    assert 'CONFIDENCE:' not in captured['payload']['messages'][0]['content']
    assert 'REASON: one short sentence' in captured['payload']['messages'][0]['content']
    assert captured['payload']['max_tokens'] == 260

def test_missing_key_fails_closed(monkeypatch):
    monkeypatch.setattr(ai_research, 'load_config', lambda: None)
    monkeypatch.delenv('AI_API_KEY', raising=False)
    result = ai_research.synthesize('EURUSD', '', 'forex')
    assert 'not configured' in result['error']
