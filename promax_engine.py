"""Supplemental research engine. Signal-only; never sends MT5 orders."""
import MetaTrader5 as mt5
import pandas as pd
import numpy as np
from multi_timeframe import connect, get_live_symbols, get_market_data, TIMEFRAMES

TF_WEIGHTS={'M1':.5,'M5':1,'M15':2,'H1':2.5,'H4':2}

def enrich(df):
    d=df.copy(); c=d.close; h=d.high; l=d.low; v=d.get('tick_volume',pd.Series(0,index=d.index))
    d['ema20']=c.ewm(span=20).mean(); d['ema50']=c.ewm(span=50).mean(); d['ema200']=c.ewm(span=200).mean()
    delta=c.diff(); gain=delta.clip(lower=0).rolling(14).mean(); loss=(-delta.clip(upper=0)).rolling(14).mean(); rs=gain/(loss.replace(0,np.nan)); d['rsi']=100-100/(1+rs)
    tr=pd.concat([h-l,(h-c.shift()).abs(),(l-c.shift()).abs()],axis=1).max(axis=1); d['atr']=tr.rolling(14).mean()
    d['macd']=c.ewm(span=12).mean()-c.ewm(span=26).mean(); d['macd_sig']=d.macd.ewm(span=9).mean()
    d['bb_mid']=c.rolling(20).mean(); sd=c.rolling(20).std(); d['bb_up']=d.bb_mid+2*sd; d['bb_dn']=d.bb_mid-2*sd
    d['adx_proxy']=((h-l).rolling(14).mean()/(d.atr.replace(0,np.nan))*100).clip(0,100) # volatility proxy, NOT true ADX
    return d

def patterns(d):
    if len(d)<5:return []
    a,b=d.iloc[-2],d.iloc[-1]; out=[]
    body=abs(b.close-b.open); rng=max(b.high-b.low,1e-12); lower=min(b.open,b.close)-b.low; upper=b.high-max(b.open,b.close)
    prevbody=abs(a.close-a.open)
    if b.close>b.open and a.close<a.open and b.close>=a.open and b.open<=a.close: out.append('Bullish engulfing')
    if b.close<b.open and a.close>a.open and b.close<=a.open and b.open>=a.close: out.append('Bearish engulfing')
    if body/rng<.12:out.append('Doji')
    if lower>body*2 and upper<body:out.append('Bullish pin bar')
    if upper>body*2 and lower<body:out.append('Bearish pin bar')
    if b.high<a.high and b.low>a.low:out.append('Inside bar')
    prior=d.iloc[-21:-1]
    if len(prior)>=10 and b.close>prior.high.max():out.append('Range breakout up')
    if len(prior)>=10 and b.close<prior.low.min():out.append('Range breakout down')
    if len(d)>=60:
        piv_hi=d.high.iloc[-60:-3].max(); piv_lo=d.low.iloc[-60:-3].min()
        if b.close>piv_hi:out.append('Structure break up (approx)')
        if b.close<piv_lo:out.append('Structure break down (approx)')
    return out

def inspect_symbol(symbol):
    market=get_market_data(symbol)
    if not market:return None
    scores={}; evidence={}; details={}; dataframes={}
    for tf,info in market.get('timeframes',{}).items():
        if not info or 'candles' not in info:continue
        df=pd.DataFrame(mt5.copy_rates_from_pos(symbol, TIMEFRAMES[tf], 0, 500)) if tf in TIMEFRAMES else None
        if df is None or len(df)<210:continue
        d=enrich(df); x=d.iloc[-2]; s=0; ev=[]
        if x.ema20>x.ema50>x.ema200:s+=2;ev.append('EMA alignment bullish')
        elif x.ema20<x.ema50<x.ema200:s-=2;ev.append('EMA alignment bearish')
        if x.rsi>55:s+=1;ev.append(f'RSI bullish ({x.rsi:.1f})')
        elif x.rsi<45:s-=1;ev.append(f'RSI bearish ({x.rsi:.1f})')
        if x.macd>x.macd_sig:s+=1;ev.append('MACD bullish')
        elif x.macd<x.macd_sig:s-=1;ev.append('MACD bearish')
        ps=patterns(d.iloc[:-1]);
        for p in ps:
            if 'Bullish' in p or 'up' in p.lower():s+=.5
            if 'Bearish' in p or 'down' in p.lower():s-=.5
        scores[tf]=max(-4,min(4,s)); evidence[tf]=ev+ps; details[tf]={'rsi':round(float(x.rsi),2) if pd.notna(x.rsi) else None,'atr':float(x.atr) if pd.notna(x.atr) else None,'patterns':ps,'close':float(x.close)};dataframes[tf]=d
    if not scores:return {'symbol':symbol,'signal':'WAIT','score':0,'details':details,'reason':'Insufficient candle history'}
    total=sum(scores.get(tf,0)*w for tf,w in TF_WEIGHTS.items())/sum(w for tf,w in TF_WEIGHTS.items() if tf in scores)
    major=[scores.get(t,0) for t in ('M15','H1','H4') if t in scores]
    # Require at least M15 plus one higher TF, and avoid contradicted direction.
    signal='WAIT';
    if total>=.65 and len(major)>=2 and scores.get('M15',0)>0 and sum(v>0 for v in major)>=2:signal='BUY'
    if total<=-.65 and len(major)>=2 and scores.get('M15',0)<0 and sum(v<0 for v in major)>=2:signal='SELL'
    tick=mt5.symbol_info_tick(symbol); bid=float(tick.bid) if tick else None; ask=float(tick.ask) if tick else None
    entry=ask if signal=='BUY' else bid if signal=='SELL' else None
    atr=details.get('M15',{}).get('atr')
    sl=tp=None
    if entry and atr and signal in ('BUY','SELL'):
        sl=entry-1.5*atr if signal=='BUY' else entry+1.5*atr
        tp=entry+3*atr if signal=='BUY' else entry-3*atr
    return {'symbol':symbol,'signal':signal,'score':round(total,2),'alignment':round(min(100,abs(total)/4*100),1),'bid':bid,'ask':ask,'entry':entry,'sl':sl,'tp':tp,'scores':scores,'evidence':evidence,'details':details,'reason':'Multi-timeframe evidence; alignment is not win probability'}

def scan(symbols=None):
    if not connect():return {'error':'MT5 connection failed'}
    available=get_live_symbols(); selected=available if not symbols or symbols==['ALL'] else [s for s in symbols if s in available]
    results=[]; errors=[]
    for s in selected:
        try:
            r=inspect_symbol(s)
            if r:results.append(r)
            else:errors.append(s)
        except Exception as e:errors.append(f'{s}: {e}')
    results.sort(key=lambda x:(x['signal']!='WAIT',x['alignment']),reverse=True)
    return {'results':results,'symbols_available':available,'count_scanned':len(selected),'errors':errors}
