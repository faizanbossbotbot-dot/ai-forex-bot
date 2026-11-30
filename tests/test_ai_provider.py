import requests
from unittest.mock import Mock
import ai_provider

def test_missing_key_does_not_call_provider(monkeypatch):
    monkeypatch.setattr(ai_provider,'load_config',lambda:None)
    monkeypatch.delenv('AI_API_KEY',raising=False)
    result,status=ai_provider.test_provider_connection()
    assert status==400 and result['ok'] is False

def test_success_never_returns_key(monkeypatch):
    monkeypatch.setattr(ai_provider,'load_config',lambda:None)
    monkeypatch.setenv('AI_API_KEY','unit-test-secret')
    monkeypatch.setenv('AI_BASE_URL','https://provider.example/v1')
    monkeypatch.setenv('AI_MODEL','test-model')
    response=Mock(status_code=200,json=lambda:{'choices':[{'message':{'content':'CONNECTION_OK'}}]},raise_for_status=lambda:None)
    captured={}
    def post(url,**kwargs): captured.update(kwargs);return response
    monkeypatch.setattr(ai_provider.requests,'post',post)
    result,status=ai_provider.test_provider_connection()
    assert status==200 and result['ok'] is True
    assert 'unit-test-secret' not in str(result)
    assert captured['headers']['Authorization']=='Bearer unit-test-secret'

def test_provider_error_classes_are_sanitized(monkeypatch):
    monkeypatch.setattr(ai_provider,'load_config',lambda:None)
    monkeypatch.setenv('AI_API_KEY','unit-test-secret')
    monkeypatch.setenv('AI_BASE_URL','https://provider.example/v1')
    for code,expected in [(401,'rejected'),(404,'not found'),(429,'quota'),(503,'server error')]:
        monkeypatch.setattr(ai_provider.requests,'post',lambda *a,_code=code,**k:Mock(status_code=_code))
        result,status=ai_provider.test_provider_connection()
        assert status==502 and expected in result['error']

def test_timeout_is_reported_without_raw_exception(monkeypatch):
    monkeypatch.setattr(ai_provider,'load_config',lambda:None)
    monkeypatch.setenv('AI_API_KEY','unit-test-secret')
    monkeypatch.setenv('AI_BASE_URL','https://provider.example/v1')
    monkeypatch.setattr(ai_provider.requests,'post',lambda *a,**k:(_ for _ in ()).throw(requests.exceptions.Timeout('secret-bearing exception')))
    result,status=ai_provider.test_provider_connection()
    assert status==502 and 'timed out' in result['error']
    assert 'secret-bearing' not in result['error']
