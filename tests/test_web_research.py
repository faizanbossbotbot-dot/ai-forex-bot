from web_research import _ResultsParser, _canonical_url, search_web
from unittest.mock import Mock
import web_research

def test_parser_extracts_search_results():
    html='''<div class="result"><a class="result__a" href="https://example.org/a">Independent Strategy Study</a><a class="result__snippet">Tested across multiple years.</a></div>'''
    parser=_ResultsParser(); parser.feed(html)
    assert parser.items[0]['title']=='Independent Strategy Study'
    assert parser.items[0]['snippet']=='Tested across multiple years.'

def test_redirect_url_is_unwrapped():
    assert _canonical_url('https://duckduckgo.com/l/?uddg=https%3A%2F%2Fexample.org%2Fx')=='https://example.org/x'

def test_empty_query_fails_closed():
    assert search_web('')['ok'] is False

def test_search_returns_source_metadata(monkeypatch):
    response=Mock(status_code=200,text='<a class="result__a" href="https://example.org">Research</a><div class="result__snippet">Snippet</div>')
    response.raise_for_status=lambda:None
    monkeypatch.setattr(web_research.requests,'get',lambda *a,**k:response)
    result=search_web('test')
    assert result['ok'] and result['results'][0]['url']=='https://example.org'
    assert 'not verified' in result['warning']

def test_parser_supports_anchor_snippet_markup():
    html='<a class="result__a" href="https://example.net">Title</a><a class="result__snippet">Snippet text</a>'
    parser=_ResultsParser(); parser.feed(html)
    assert parser.items[0]['snippet']=='Snippet text'
