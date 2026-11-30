"""Read-only MT5 position sizing preview. Never sends orders."""
from __future__ import annotations
import math

def calculate_position_size(mt5, symbol, side, entry, stop_loss, risk_percent,
                            account=None, max_risk_percent=1.0):
    side=str(side).upper()
    try:
        entry=float(entry); stop_loss=float(stop_loss); risk_percent=float(risk_percent)
    except (TypeError, ValueError):
        raise ValueError("Entry, stop loss and risk percent must be numbers.")
    if side not in ("BUY","SELL"):
        raise ValueError("Side must be BUY or SELL.")
    if not all(math.isfinite(x) for x in (entry,stop_loss,risk_percent)):
        raise ValueError("Inputs must be finite numbers.")
    if entry <= 0 or stop_loss <= 0:
        raise ValueError("Entry and stop loss must be positive.")
    if not (0 < risk_percent <= max_risk_percent):
        raise ValueError(f"Risk must be above 0 and no more than {max_risk_percent}%.")
    if (side=="BUY" and stop_loss>=entry) or (side=="SELL" and stop_loss<=entry):
        raise ValueError("Stop loss is on the wrong side of entry.")
    account=account or mt5.account_info()
    if account is None:
        raise RuntimeError("MT5 account information unavailable.")
    equity=float(account.equity)
    free_margin=float(account.margin_free)
    if not math.isfinite(equity) or equity <= 0:
        raise ValueError("Invalid account equity.")
    info=mt5.symbol_info(symbol)
    if info is None:
        raise ValueError("Symbol not found; check broker symbol suffix.")
    if getattr(info,"visible",True) is False:
        raise ValueError("Symbol is not visible in Market Watch.")
    point=float(getattr(info,"point",0) or 0)
    if point<=0:
        raise ValueError("Broker symbol point value is invalid.")
    min_stop=float(getattr(info,"trade_stops_level",0) or 0)*point
    if abs(entry-stop_loss) < min_stop:
        raise ValueError("Stop loss is closer than broker minimum stop distance.")
    order_type=mt5.ORDER_TYPE_BUY if side=="BUY" else mt5.ORDER_TYPE_SELL
    one_lot=mt5.order_calc_profit(order_type,symbol,1.0,entry,stop_loss)
    if one_lot is None or not math.isfinite(float(one_lot)) or float(one_lot)>=0:
        raise RuntimeError("Broker loss estimate unavailable or invalid.")
    risk_cash=equity*risk_percent/100.0
    raw_volume=risk_cash/abs(float(one_lot))
    step=float(getattr(info,"volume_step",0) or 0)
    vmin=float(getattr(info,"volume_min",0) or 0)
    vmax=float(getattr(info,"volume_max",0) or 0)
    if min(step,vmin,vmax)<=0 or vmax<vmin:
        raise ValueError("Broker volume limits are invalid.")
    # Round DOWN to broker step. Never round up to minimum volume.
    volume=math.floor((raw_volume+1e-12)/step)*step
    precision=max(0,len(f"{step:.10f}".rstrip("0").split(".")[-1]))
    volume=round(volume,precision)
    if volume < vmin:
        return {"allowed":False,"reason":"Calculated volume is below broker minimum; do not increase it.",
                "risk_cash":round(risk_cash,2),"raw_volume":round(raw_volume,6),"volume":0.0}
    volume=min(volume,vmax)
    estimated=mt5.order_calc_profit(order_type,symbol,volume,entry,stop_loss)
    if estimated is None or not math.isfinite(float(estimated)) or float(estimated)>=0:
        raise RuntimeError("Final broker loss estimate unavailable.")
    estimated_loss=abs(float(estimated))
    if estimated_loss > risk_cash*1.001:
        return {"allowed":False,"reason":"Rounded volume exceeds the risk budget; rejected.",
                "risk_cash":round(risk_cash,2),"estimated_loss":round(estimated_loss,2),"volume":0.0}
    tick=mt5.symbol_info_tick(symbol)
    quote=None if tick is None else (getattr(tick,"ask",0) if side=="BUY" else getattr(tick,"bid",0))
    margin=None
    if quote and quote>0:
        margin=mt5.order_calc_margin(order_type,symbol,volume,float(quote))
    if margin is not None and float(margin)>free_margin:
        return {"allowed":False,"reason":"Estimated margin exceeds free margin.",
                "risk_cash":round(risk_cash,2),"estimated_loss":round(estimated_loss,2),
                "estimated_margin":round(float(margin),2),"volume":0.0}
    return {"allowed":True,"symbol":symbol,"side":side,"entry":entry,"stop_loss":stop_loss,
            "risk_percent":risk_percent,"equity":round(equity,2),"risk_cash":round(risk_cash,2),
            "loss_per_lot":round(abs(float(one_lot)),4),"raw_volume":round(raw_volume,6),
            "volume":volume,"estimated_loss":round(estimated_loss,2),
            "estimated_margin":None if margin is None else round(float(margin),2),
            "warning":"Estimate only; commissions, swaps, slippage, gaps and execution differences may increase loss. No order was placed."}
