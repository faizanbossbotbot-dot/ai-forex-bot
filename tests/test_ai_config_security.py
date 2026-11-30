import os
import ai_config

def test_save_preserves_blank_secret_and_masks(tmp_path, monkeypatch):
    path=tmp_path/'.env'; monkeypatch.setattr(ai_config,'ENV_FILE',path)
    monkeypatch.setenv('AI_API_KEY','')
    ai_config.save({'AI_API_KEY':'local-test-key','AI_MODEL':'test-model'})
    ai_config.save({'AI_API_KEY':'','AI_MODEL':'next-model'})
    text=path.read_text()
    assert 'local-test-key' in text and 'next-model' in text
    assert 'local-test-key' not in str(ai_config.masked())

def test_rejects_multiline_and_credential_url(tmp_path, monkeypatch):
    monkeypatch.setattr(ai_config,'ENV_FILE',tmp_path/'.env')
    try: ai_config.save({'AI_API_KEY':'abc\nINJECTED=value'})
    except ValueError: pass
    else: raise AssertionError('multiline key accepted')
    try: ai_config.save({'AI_BASE_URL':'https://user:pass@example.org/v1'})
    except ValueError: pass
    else: raise AssertionError('credential-bearing URL accepted')
