from datetime import datetime, timezone

def review_signal(signal, *, spread_points=None, max_spread_points=30,
                  risk_percent=0.5, max_risk_percent=1.0, data_age_seconds=None,
                  max_data_age_seconds=30):
    """Rule-based review gate; not a prediction or profitability guarantee."""
    reasons=[]
    direction=str(signal.get("signal","WAIT")).upper()
    if direction not in ("BUY","SELL"):
        reasons.append("Signal is WAIT or unsupported.")
    entry=signal.get("entry")
    sl=signal.get("sl", signal.get("stop_loss"))
    tp=signal.get("tp", signal.get("take_profit"))
    try:
        entry=float(entry); sl=float(sl); tp=float(tp)
        if entry<=0 or sl<=0 or tp<=0: raise ValueError()
    except (TypeError,ValueError):
        entry=sl=tp=None
        reasons.append("Entry, stop-loss and take-profit must be valid positive prices.")
    if direction=="BUY" and entry is not None:
        if not sl<entry<tp: reasons.append("BUY requires SL < entry < TP.")
    if direction=="SELL" and entry is not None:
        if not tp<entry<sl: reasons.append("SELL requires TP < entry < SL.")
    try:
        risk=float(risk_percent)
        if risk<=0 or risk>float(max_risk_percent): reasons.append("Risk percent exceeds configured cap.")
    except (TypeError,ValueError):
        reasons.append("Risk percent is invalid.")
    if spread_points is None: reasons.append("Spread unavailable; cannot approve.")
    else:
        try:
            if float(spread_points)>float(max_spread_points): reasons.append("Spread exceeds limit.")
        except (TypeError,ValueError): reasons.append("Spread value invalid.")
    if data_age_seconds is None: reasons.append("Tick age unavailable; cannot approve.")
    else:
        try:
            if float(data_age_seconds)>float(max_data_age_seconds): reasons.append("Market data is stale.")
        except (TypeError,ValueError): reasons.append("Tick age invalid.")
    status="REJECTED" if any("exceeds" in r or "requires" in r or "invalid" in r for r in reasons) else ("WAIT" if reasons else "APPROVED")
    return {"status":status,"reasons":reasons,"reviewed_at_utc":datetime.now(timezone.utc).isoformat(),
            "note":"Rule gate only; not a win-probability estimate and not an order execution authorization."}
