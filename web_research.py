"""Free public-web research using DuckDuckGo HTML results. No API key required.

Search snippets are leads, not verified facts. Full article content is not fetched.
"""
from __future__ import annotations
from html.parser import HTMLParser
from urllib.parse import parse_qs, urlparse
import requests

SEARCH_URL = "https://html.duckduckgo.com/html/"

class _ResultsParser(HTMLParser):
    def __init__(self):
        super().__init__(); self.items=[]; self._current=None; self._capture=None; self._capture_tag=None; self._buf=[]
    def _flush(self):
        if self._current and self._current.get('title') and self._current.get('url'):
            self.items.append(self._current)
        self._current=None
    def handle_starttag(self, tag, attrs):
        attrs=dict(attrs); classes=set((attrs.get('class') or '').split())
        if tag=='a' and 'result__a' in classes:
            self._flush(); self._current={'title':'','url':attrs.get('href',''),'snippet':''}
            self._capture='title'; self._capture_tag=tag; self._buf=[]
        elif self._current is not None and 'result__snippet' in classes:
            self._capture='snippet'; self._capture_tag=tag; self._buf=[]
    def handle_data(self, data):
        if self._current is not None and self._capture: self._buf.append(data)
    def handle_endtag(self, tag):
        if self._current is None or not self._capture or tag!=self._capture_tag: return
        value=' '.join(' '.join(self._buf).split())
        self._current[self._capture]=value[:600] if self._capture=='snippet' else value[:240]
        was_snippet=self._capture=='snippet'
        self._capture=None; self._capture_tag=None; self._buf=[]
        if was_snippet: self._flush()

def _canonical_url(raw):
    parsed=urlparse(raw)
    if parsed.netloc.endswith('duckduckgo.com'):
        target=parse_qs(parsed.query).get('uddg',[''])[0]
        if target: raw=target
    p=urlparse(raw)
    return raw if p.scheme in ('http','https') and p.netloc else ''

def search_web(query: str, *, max_results: int=8, timeout: int=12) -> dict:
    query=' '.join(str(query or '').split())[:300]
    if not query: return {'ok':False,'query':'','results':[],'error':'Search query is empty.'}
    try:
        response=requests.get(SEARCH_URL,params={'q':query,'kl':'us-en'},headers={'User-Agent':'Mozilla/5.0 (compatible; TradingResearch/1.0)'},timeout=timeout)
        response.raise_for_status()
        parser=_ResultsParser(); parser.feed(response.text)
        clean=[]; seen=set()
        for item in parser.items:
            url=_canonical_url(item.get('url',''))
            if not url or url in seen: continue
            seen.add(url); clean.append({'title':item['title'][:240],'url':url,'snippet':item.get('snippet','')[:600]})
            if len(clean)>=max(1,min(int(max_results),10)): break
        return {'ok':bool(clean),'query':query,'results':clean,'source':'DuckDuckGo public HTML search',
                'warning':'Search result titles/snippets are discovery leads, not verified claims or full article text. Open and independently verify primary sources; publication dates may be absent.'}
    except requests.RequestException as exc:
        return {'ok':False,'query':query,'results':[],'source':'DuckDuckGo public HTML search','error':'Public web search unavailable: '+type(exc).__name__}
