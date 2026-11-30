"""OpenAI-compatible provider connectivity check; never returns credentials."""
import os
import requests
from ai_config import load_config


def test_provider_connection():
    load_config()
    key=os.getenv('AI_API_KEY')
    base=os.getenv('AI_BASE_URL','https://api.openai.com/v1').rstrip('/')
    model=os.getenv('AI_MODEL','gpt-4o-mini')
    if not key: return {'ok':False,'error':'API key missing. Save it in local Settings first.'},400
    if not base.startswith(('https://','http://')): return {'ok':False,'error':'Base URL must begin with http:// or https://'},400
    try:
        response=requests.post(base+'/chat/completions',headers={'Authorization':'Bearer '+key,'Content-Type':'application/json'},
            json={'model':model,'messages':[{'role':'user','content':'Reply with exactly: CONNECTION_OK'}],'temperature':0,'max_tokens':20},timeout=20)
        if response.status_code in (401,403): return {'ok':False,'error':'Provider rejected the API key (authentication/permission error). Verify the key and provider access.'},502
        if response.status_code==404: return {'ok':False,'error':'Endpoint or model not found. Check Base URL and model name.'},502
        if response.status_code==429: return {'ok':False,'error':'Provider rate limit or quota exceeded. Check provider limits and billing.'},502
        if response.status_code>=500: return {'ok':False,'error':'Provider server error. Try again later.'},502
        response.raise_for_status()
        content=response.json().get('choices',[{}])[0].get('message',{}).get('content','')
        return {'ok':True,'model':model,'response':str(content)[:100],'note':'Provider connection test only; no trading action.'},200
    except requests.exceptions.Timeout: return {'ok':False,'error':'Provider request timed out after 20 seconds.'},502
    except requests.exceptions.ConnectionError: return {'ok':False,'error':'Could not reach provider. Check internet connection and Base URL.'},502
    except Exception: return {'ok':False,'error':'Connection test failed due to an unexpected response. Check settings and server logs locally.'},502
