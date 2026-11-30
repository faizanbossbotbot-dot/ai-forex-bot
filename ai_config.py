"""Local .env configuration helpers; never return secrets to the browser."""
from pathlib import Path
import os, json, tempfile
ENV_FILE=Path(__file__).parent/'.env'
KEYS=['AI_API_KEY','AI_BASE_URL','AI_MODEL','WEB_SEARCH_API_KEY','SPORTS_API_KEY']
DEFAULTS={'AI_BASE_URL':'https://api.openai.com/v1','AI_MODEL':'gpt-4o-mini'}
def load_config():
    try:
        from dotenv import load_dotenv
        load_dotenv(ENV_FILE, override=True)
    except ImportError:
        if ENV_FILE.exists():
            for line in ENV_FILE.read_text(encoding='utf-8').splitlines():
                if '=' in line and not line.lstrip().startswith('#'):
                    k,v=line.split('=',1);os.environ[k.strip()] = v.strip().strip('"')
    for k,v in DEFAULTS.items():
        if not os.getenv(k): os.environ[k]=v
def masked():
    load_config();return {k:('configured' if os.getenv(k) else 'not set') for k in KEYS}
def save(data):
    """Persist only known settings atomically; preserve omitted non-empty values."""
    if not isinstance(data,dict): raise ValueError('Settings payload must be an object.')
    old={}
    if ENV_FILE.exists():
        try:
            from dotenv import dotenv_values
            old={k:str(v) for k,v in dotenv_values(ENV_FILE).items() if k in KEYS and v is not None}
        except Exception:
            for line in ENV_FILE.read_text(encoding='utf-8').splitlines():
                if '=' in line and not line.lstrip().startswith('#'):
                    k,v=line.split('=',1)
                    if k.strip() in KEYS: old[k.strip()]=v.strip().strip('"\'')
    for k in KEYS:
        value=data.get(k)
        if value is None or not str(value).strip(): continue
        value=str(value).strip()
        if any(ch in value for ch in ('\r','\n','\x00')): raise ValueError(f'{k} contains invalid control characters.')
        if k=='AI_BASE_URL':
            from urllib.parse import urlparse
            parsed=urlparse(value)
            if parsed.scheme not in ('https','http') or not parsed.netloc or parsed.username or parsed.password:
                raise ValueError('AI_BASE_URL must be a valid HTTP(S) URL without embedded credentials.')
            value=value.rstrip('/')
        old[k]=value
    for k,v in DEFAULTS.items(): old.setdefault(k,v)
    content=''.join(f'{k}={json.dumps(v,ensure_ascii=False)}\n' for k,v in old.items() if k in KEYS)
    ENV_FILE.parent.mkdir(parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(prefix='.env.',dir=str(ENV_FILE.parent),text=True)
    try:
        with os.fdopen(fd,'w',encoding='utf-8') as handle: handle.write(content); handle.flush(); os.fsync(handle.fileno())
        try: os.chmod(tmp,0o600)
        except OSError: pass
        os.replace(tmp,ENV_FILE)
        try: ENV_FILE.chmod(0o600)
        except OSError: pass
    finally:
        if os.path.exists(tmp): os.unlink(tmp)
    load_config()
