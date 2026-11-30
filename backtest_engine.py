"""Cost-aware, next-bar EMA crossover backtest. Research only; never places orders."""
from __future__ import annotations
import math
import pandas as pd

def run_backtest(rates, *, fast=20, slow=50, point=0.00001, slippage_points=0.0, commission_pct_per_side=0.0):
    if fast < 2 or slow <= fast: raise ValueError("Require 2 <= fast < slow.")
    if point <= 0 or not math.isfinite(point): raise ValueError("point must be positive and finite.")
    if slippage_points < 0 or commission_pct_per_side < 0: raise ValueError("Costs cannot be negative.")
    df=pd.DataFrame(rates).copy()
    if "close" not in df or len(df)<slow+5: raise ValueError(f"At least {slow+5} close prices are required.")
    df["close"]=pd.to_numeric(df.close,errors="coerce"); df=df.dropna(subset=["close"]).reset_index(drop=True)
    if len(df)<slow+5 or (df.close<=0).any(): raise ValueError("Insufficient valid positive close prices.")
    df["fast"]=df.close.ewm(span=fast,adjust=False).mean(); df["slow"]=df.close.ewm(span=slow,adjust=False).mean()
    df["target"]=(df.fast>df.slow).astype(int)-(df.fast<df.slow).astype(int)
    df["position"]=df.target.shift(1).fillna(0)
    df["market_return"]=df.close.pct_change().fillna(0)
    changes=df.position.diff().abs().fillna(df.position.abs())
    if "spread" in df:
        spread=pd.to_numeric(df.spread,errors="coerce").fillna(0).clip(lower=0)*point/df.close
        spread_note="historical MT5 spread column"
    else:
        spread=pd.Series(0.0,index=df.index); spread_note="not available; treated as zero"
    costs=spread*changes+(slippage_points*point/df.close)*changes+(commission_pct_per_side/100.0)*changes
    df["net_return"]=df.position*df.market_return-costs
    df["equity"]=(1+df.net_return).cumprod(); dd=df.equity/df.equity.cummax()-1
    std=float(df.net_return.std(ddof=1)) if len(df)>1 else 0.0
    sharpe=float(df.net_return.mean())/std*math.sqrt(252) if std>0 else 0.0
    stride=max(1,len(df)//100)
    return {"bars":int(len(df)),"fast_ema":fast,"slow_ema":slow,"total_return_pct":round((float(df.equity.iloc[-1])-1)*100,4),"max_drawdown_pct":round(float(dd.min())*100,4),"position_changes":int((changes>0).sum()),"sharpe_proxy":round(sharpe,3),"spread_cost_used":spread_note,"slippage_points":float(slippage_points),"commission_pct_per_side":float(commission_pct_per_side),"equity_curve":[round(float(x),6) for x in df.equity.iloc[::stride]],"warning":"EMA research backtest only. No lot sizing, swaps, tick-level fills, market impact or out-of-sample guarantee. Sharpe is a proxy."}
