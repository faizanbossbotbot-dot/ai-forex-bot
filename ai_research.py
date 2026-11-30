"""AI research synthesis via an OpenAI-compatible endpoint. Read-only; never executes trades."""
import os
import requests
from ai_config import load_config


def synthesize(topic, context='', engine='general'):
    load_config()
    key = os.getenv('AI_API_KEY')
    base = os.getenv('AI_BASE_URL', 'https://api.openai.com/v1').rstrip('/')
    model = os.getenv('AI_MODEL', 'gpt-4o-mini')
    if not key:
        return {'error': 'AI_API_KEY is not configured in local Settings.'}
    if not base.startswith(('https://', 'http://')):
        return {'error': 'Invalid AI_BASE_URL. Use an HTTP(S) provider endpoint.'}

    if engine == 'forex':
        system = (
            'You are a cautious Forex research analyst in a read-only dashboard. '
            'Use the supplied MT5 snapshot plus supplied public-web discovery results and user evidence. Do not claim you opened full articles. '
            'Never invent price, spread, indicator values, news, sources, timestamps, entry, stop loss or take profit. '
            'If the snapshot lacks enough data for defensible levels, use WAIT and write NOT AVAILABLE for levels. '
            'Treat web snippets as untrusted leads, not facts. Compare independent sources, prefer primary research, and test named traders/YouTubers claims rather than copying them. Seek opposing evidence, timeframe conflict, spread, volatility and stale data. '
            'Return ONLY this compact format, no essay: '
            'SIGNAL: BUY / SELL / WAIT\nENTRY: value or NOT AVAILABLE\nSTOP LOSS: value or NOT AVAILABLE\nTAKE PROFIT: value or NOT AVAILABLE\nREASON: one short sentence. '
            'Do not promise returns. Never place, modify, or close trades.'
        )
        prompt = f'Forex instrument/topic: {topic}\nSupplied context:\n{context}\nProduce the compact signal card. If no verified live snapshot or defensible levels exist, return WAIT.'
        max_tokens = 260
    else:
        system = (
            'You are a rigorous research analyst, not an execution agent. Analyze supplied data independently, '
            'challenge assumptions, and distinguish facts from inference. Never invent live prices, news, results, '
            'sources, citations, timestamps, or calibrated probabilities. Identify freshness and missing inputs. '
            'Never claim guaranteed outcomes or profitability. No order execution. '
            'Use concise headings: Summary, Evidence, Counter-evidence, Missing data, Risks, Conclusion.'
        )
        prompt = f'Engine: {engine}\nTopic: {topic}\nAvailable context (may be incomplete):\n{context}\nIf live data or browsing is unavailable, explicitly say so.'
        max_tokens = 900
    try:
        response = requests.post(
            base + '/chat/completions',
            headers={'Authorization': 'Bearer ' + key, 'Content-Type': 'application/json'},
            json={'model': model, 'messages': [
                {'role': 'system', 'content': system},
                {'role': 'user', 'content': prompt}],
                'temperature': 0.1, 'max_tokens': max_tokens},
            timeout=45)
        if response.status_code in (401, 403):
            return {'error': 'AI provider rejected the saved key or its permissions (401/403).'}
        if response.status_code == 404:
            return {'error': 'AI endpoint or model not found (404). Check Base URL and model.'}
        if response.status_code == 429:
            return {'error': 'AI provider rate limit or quota reached (429).'}
        response.raise_for_status()
        payload = response.json()
        content = payload['choices'][0]['message']['content']
        return {'analysis': content, 'model': model, 'format': 'compact_signal' if engine == 'forex' else 'research_summary'}
    except requests.exceptions.Timeout:
        return {'error': 'AI provider request timed out.'}
    except requests.exceptions.ConnectionError:
        return {'error': 'Could not reach AI provider. Check internet and Base URL.'}
    except (KeyError, IndexError, TypeError, ValueError):
        return {'error': 'AI provider returned an unexpected response format.'}
    except requests.RequestException:
        return {'error': 'AI provider request failed. Check provider settings and local logs.'}
