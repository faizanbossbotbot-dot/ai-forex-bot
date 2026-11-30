"""Single-bar-hold, next-bar strategy comparison on historical OHLC data.

The input must be real historical broker candles when called from the dashboard.
Unit tests may use deterministic synthetic fixtures only to verify arithmetic.
No order execution is present.
"""
from __future__ import annotations
import math
import pandas as pd
from strategies import STRATEGIES


def _metrics(returns, trade_returns):
    series=pd.Series(returns,dtype='float64')
    equity=(1.0+series).cumprod()
    peak=equity.cummax()
    drawdown=equity/peak-1.0
    wins=sum(x>0 for x in trade_returns); losses=sum(x<0 for x in trade_returns)
    gross_profit=sum(x for x in trade_returns if x>0)
    gross_loss=-sum(x for x in trade_returns if x<0)
    return {
        'bars_tested':int(len(series)), 'trades':len(trade_returns),
        'wins':wins,'losses':losses,
        'win_rate_pct':round(100*wins/len(trade_returns),2) if trade_returns else None,
        'net_return_pct':round((float(equity.iloc[-1])-1)*100,4) if len(equity) else 0.0,
        'max_drawdown_pct':round(float(drawdown.min())*100,4) if len(drawdown) else 0.0,
        'profit_factor':round(gross_profit/gross_loss,4) if gross_loss>0 else (None if gross_profit==0 else 'INF'),
    }


def run_strategy_backtest(rates, *, strategy_names=None, point=0.00001,
                          slippage_points=0.0, commission_pct_per_side=0.0,
                          max_bars=2500):
    df=pd.DataFrame(rates).copy().reset_index(drop=True)
    required={'open','high','low','close'}
    if not required.issubset(df.columns): raise ValueError('Historical data must contain OHLC columns.')
    if len(df)<230: raise ValueError('At least 230 historical candles are required for strategy warm-up.')
    if not math.isfinite(float(point)) or float(point)<=0: raise ValueError('Point size must be positive and finite.')
    if not (0<=float(slippage_points)<=10000 and 0<=float(commission_pct_per_side)<=5): raise ValueError('Invalid transaction costs.')
    names=list(strategy_names or STRATEGIES.keys())
    if not names or any(n not in STRATEGIES for n in names): raise ValueError('Unknown or empty strategy selection.')
    if len(df)>max_bars+230: df=df.iloc[-(max_bars+230):].reset_index(drop=True)
    for col in required: df[col]=pd.to_numeric(df[col],errors='coerce')
    df=df.dropna(subset=list(required)).reset_index(drop=True)
    if (df[['open','high','low','close']]<=0).any().any(): raise ValueError('Historical OHLC prices must be positive.')
    if len(df)<230: raise ValueError('Not enough valid historical candles after data cleaning.')
    output=[]
    # t is a completed signal candle. A following row is supplied as the
    # strategy's forming-candle placeholder and excluded by each strategy.
    for name in names:
        strategy=STRATEGIES[name]; net_returns=[]; trade_returns=[]; signal_counts={'BUY':0,'SELL':0,'WAIT':0}
        for t in range(210,len(df)-1):
            window=df.iloc[:t+2]
            try:
                result=strategy(window)
                signal=str(result.get('signal','WAIT')).upper() if isinstance(result,dict) else 'WAIT'
            except Exception:
                signal='WAIT'
            if signal not in signal_counts: signal='WAIT'
            signal_counts[signal]+=1
            gross=0.0
            if signal in ('BUY','SELL'):
                direction=1 if signal=='BUY' else -1
                entry=float(df.iloc[t]['close']); exit_price=float(df.iloc[t+1]['close'])
                gross=direction*(exit_price/entry-1.0)
                # Round-trip spread/slippage/commission, conservative one-bar holding.
                spread=float(df.iloc[t+1].get('spread',0) or 0) if 'spread' in df.columns else 0.0
                cost=2.0*((max(0.0,spread)*float(point)/entry)+(float(slippage_points)*float(point)/entry)+(float(commission_pct_per_side)/100.0))
                net=gross-cost; trade_returns.append(net)
            else: net=0.0
            net_returns.append(net)
        output.append({'strategy':name,'signals':signal_counts,**_metrics(net_returns,trade_returns)})
    output.sort(key=lambda x:(x['net_return_pct'],x['max_drawdown_pct']),reverse=True)
    return {'method':'closed-candle signal, next-bar close-to-close, one-bar hold; round-trip costs applied',
            'bars':len(df),'comparison':output,
            'warning':'Historical research only; one-bar holding assumption, candle-close fills, no tick-level spread path, swaps, market impact or latency. Results are not proof of future performance.'}
