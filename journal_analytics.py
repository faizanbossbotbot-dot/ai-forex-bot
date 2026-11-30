"""Descriptive analytics for manually reviewed research signals; not broker P&L."""
from collections import defaultdict

VALID = {'WIN', 'LOSS', 'BREAKEVEN'}

def summarize(entries):
    if not isinstance(entries, list):
        entries = []
    reviewed = [e for e in entries if isinstance(e, dict) and e.get('status') == 'CLOSED' and e.get('outcome') in VALID]
    wins = sum(e['outcome'] == 'WIN' for e in reviewed)
    losses = sum(e['outcome'] == 'LOSS' for e in reviewed)
    breakeven = sum(e['outcome'] == 'BREAKEVEN' for e in reviewed)
    by_symbol = defaultdict(lambda: {'reviewed': 0, 'wins': 0, 'losses': 0, 'breakeven': 0})
    for e in reviewed:
        row = by_symbol[str(e.get('symbol') or 'UNKNOWN')]
        row['reviewed'] += 1
        key = {'WIN': 'wins', 'LOSS': 'losses', 'BREAKEVEN': 'breakeven'}[e['outcome']]
        row[key] += 1
    for row in by_symbol.values():
        decisive = row['wins'] + row['losses']
        row['win_rate_pct'] = round(row['wins'] / decisive * 100, 2) if decisive else None
    decisive = wins + losses
    return {
        'total_signals': len(entries),
        'open_signals': sum(isinstance(e, dict) and e.get('status') == 'OPEN' for e in entries),
        'reviewed_closed': len(reviewed),
        'wins': wins, 'losses': losses, 'breakeven': breakeven,
        'win_rate_pct': round(wins / decisive * 100, 2) if decisive else None,
        'by_symbol': dict(sorted(by_symbol.items())),
        'disclaimer': 'Based only on manually entered journal outcomes; not verified broker trades, realized P&L, or a strategy performance guarantee.'
    }
