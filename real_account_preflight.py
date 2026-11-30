"""Read-only MT5 account/symbol readiness checks. This module cannot place orders."""
from __future__ import annotations

import math
from dataclasses import asdict, dataclass
from typing import Any


@dataclass
class Check:
    name: str
    passed: bool
    detail: str


def inspect(symbol: str, risk_pct: float = 0.25, max_spread_points: int = 30, mt5_module: Any = None) -> dict:
    """Inspect current terminal/account/symbol state without changing broker state.

    ``mt5_module`` is injectable for deterministic tests. No account number,
    server name, balance, or other identifying account data is returned.
    """
    symbol = str(symbol or '').strip()[:40]
    if not symbol:
        raise ValueError('A broker symbol is required.')
    try:
        risk_pct = float(risk_pct)
        max_spread_points = int(max_spread_points)
    except (TypeError, ValueError):
        raise ValueError('Risk and spread limits must be numeric.')
    if not math.isfinite(risk_pct) or not 0 < risk_pct <= 0.5:
        raise ValueError('Preflight risk input must be greater than 0 and no more than 0.5%.')
    if not 1 <= max_spread_points <= 10000:
        raise ValueError('Maximum spread must be between 1 and 10000 points.')
    if mt5_module is None:
        try:
            import MetaTrader5 as mt5_module
        except Exception:
            return {'symbol': symbol, 'ready': False, 'checks': [asdict(Check('MT5 package', False, 'MetaTrader5 is not installed in this Python environment.'))], 'order_sending': False, 'note': 'Read-only preflight. No orders are sent, modified, or closed.'}

    checks: list[Check] = []
    initialized = False
    try:
        initialized = bool(mt5_module.initialize())
        if not initialized:
            checks.append(Check('MT5 terminal', False, f'Initialization failed: {mt5_module.last_error()}'))
            return {'symbol': symbol, 'ready': False, 'checks': [asdict(c) for c in checks], 'order_sending': False, 'note': 'Read-only preflight. No orders are sent, modified, or closed.'}

        account = mt5_module.account_info()
        info = mt5_module.symbol_info(symbol)
        tick = mt5_module.symbol_info_tick(symbol)
        checks.append(Check('Account available', account is not None, 'Account metadata available' if account else 'No account metadata returned'))
        checks.append(Check('Symbol available', info is not None, 'Broker symbol metadata available' if info else 'Symbol not found; check broker spelling and Market Watch'))
        checks.append(Check('Live tick available', tick is not None, 'Current broker tick available' if tick else 'No current tick returned'))

        if account is not None:
            demo_mode = getattr(mt5_module, 'ACCOUNT_TRADE_MODE_DEMO', 0)
            is_demo = getattr(account, 'trade_mode', None) == demo_mode
            checks.append(Check('Demo account', is_demo, 'Demo account detected' if is_demo else 'Not confirmed as a demo account; this release remains read-only'))
            allowed = bool(getattr(account, 'trade_allowed', False))
            checks.append(Check('Broker trading permission flag', allowed, 'Terminal/account permission flag is enabled' if allowed else 'Terminal/account trading permission is disabled'))

        if info is not None and tick is not None:
            point = float(getattr(info, 'point', 0) or 0)
            bid = float(getattr(tick, 'bid', float('nan')))
            ask = float(getattr(tick, 'ask', float('nan')))
            valid_quote = point > 0 and math.isfinite(point) and math.isfinite(bid) and math.isfinite(ask) and bid > 0 and ask >= bid
            checks.append(Check('Quote validity', valid_quote, 'Bid/ask and point size are valid' if valid_quote else 'Invalid bid/ask or point-size metadata'))
            if valid_quote:
                spread = (ask - bid) / point
                checks.append(Check('Spread limit', spread <= max_spread_points, f'{spread:.1f} points; configured maximum {max_spread_points}'))
            trade_disabled = getattr(mt5_module, 'SYMBOL_TRADE_MODE_DISABLED', 0)
            trade_mode = getattr(info, 'trade_mode', None)
            trade_mode_ok = trade_mode is not None and trade_mode != trade_disabled
            checks.append(Check('Symbol trade mode', trade_mode_ok, 'Symbol is not marked disabled' if trade_mode_ok else 'Broker trade-mode metadata is missing or symbol is disabled'))
            stops_level = getattr(info, 'trade_stops_level', None)
            checks.append(Check('Stops metadata', isinstance(stops_level, (int, float)) and stops_level >= 0, f'Stop level metadata: {stops_level}'))

        checks.append(Check('Risk input ceiling', True, f'{risk_pct:g}%; preflight ceiling is 0.5%'))
        ready = bool(checks) and all(c.passed for c in checks)
        return {'symbol': symbol, 'ready': ready, 'checks': [asdict(c) for c in checks], 'order_sending': False, 'note': 'Read-only readiness report. A pass is not trade approval or proof of profitability; this project has no order execution.'}
    finally:
        if initialized:
            try:
                mt5_module.shutdown()
            except Exception:
                pass
