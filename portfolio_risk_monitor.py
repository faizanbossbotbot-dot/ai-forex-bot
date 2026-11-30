"""Read-only MT5 open-position risk monitor. Never submits or modifies orders."""
from __future__ import annotations
import math


def build_portfolio_snapshot(mt5, risk_alert_pct=1.0):
    if not (0 < float(risk_alert_pct) <= 10):
        raise ValueError("risk_alert_pct must be between 0 and 10")
    account = mt5.account_info()
    if account is None:
        raise RuntimeError("MT5 account information unavailable")
    equity = float(account.equity)
    if not math.isfinite(equity) or equity <= 0:
        raise ValueError("Account equity is invalid")
    positions = mt5.positions_get()
    if positions is None:
        raise RuntimeError("MT5 could not retrieve open positions")
    rows, known_risk, unknown = [], 0.0, 0
    floating = 0.0
    for p in positions:
        symbol = str(getattr(p, "symbol", ""))
        side = "BUY" if int(p.type) == int(mt5.POSITION_TYPE_BUY) else "SELL"
        volume, entry, sl = float(p.volume), float(p.price_open), float(p.sl or 0)
        pnl = float(getattr(p, "profit", 0.0))
        floating += pnl
        row = {"ticket": int(p.ticket), "symbol": symbol, "side": side,
               "volume": volume, "entry": entry, "stop_loss": sl or None,
               "floating_profit": round(pnl, 2), "risk_to_stop": None,
               "risk_status": "UNKNOWN"}
        if sl <= 0:
            row["risk_status"] = "MISSING_SL"
            unknown += 1
        elif (side == "BUY" and sl >= entry) or (side == "SELL" and sl <= entry):
            row["risk_status"] = "INVALID_SL"
            unknown += 1
        else:
            close_type = mt5.ORDER_TYPE_SELL if side == "BUY" else mt5.ORDER_TYPE_BUY
            estimate = mt5.order_calc_profit(close_type, symbol, volume, entry, sl)
            if estimate is None or not math.isfinite(float(estimate)) or float(estimate) >= 0:
                row["risk_status"] = "UNAVAILABLE"
                unknown += 1
            else:
                loss = abs(float(estimate))
                row["risk_to_stop"] = round(loss, 2)
                row["risk_status"] = "ESTIMATED"
                known_risk += loss
        rows.append(row)
    known_pct = known_risk / equity * 100
    alerts = []
    if unknown:
        alerts.append(f"{unknown} position(s) have unknown stop-loss risk; total portfolio risk is incomplete.")
    if known_pct > float(risk_alert_pct):
        alerts.append(f"Known stop-loss risk is above the {risk_alert_pct:.2f}% equity alert threshold.")
    if not positions:
        alerts.append("No open MT5 positions were found.")
    return {
        "positions_count": len(rows), "equity": round(equity, 2),
        "floating_profit": round(floating, 2),
        "known_risk_to_stops": round(known_risk, 2),
        "known_risk_pct_equity": round(known_pct, 3),
        "risk_alert_threshold_pct": float(risk_alert_pct),
        "unknown_risk_positions": unknown,
        "risk_complete": unknown == 0,
        "alerts": alerts, "positions": rows,
        "warning": "Read-only estimate to current stop losses. Gaps, slippage, commissions and swaps can increase losses. Unknown-risk positions are excluded from known-risk total. No orders are sent or modified."
    }
