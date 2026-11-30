"""EMA trend pullback strategy; research signal only."""
def analyze(df):
    if df is None or len(df) < 60:
        return {"signal":"WAIT","reason":"Insufficient candle history"}
    d = df.iloc[:-1].copy()  # exclude forming candle
    close = d["close"].astype(float)
    fast = close.ewm(span=20, adjust=False).mean()
    slow = close.ewm(span=50, adjust=False).mean()
    c, f, s = float(close.iloc[-1]), float(fast.iloc[-1]), float(slow.iloc[-1])
    prev, pf = float(close.iloc[-2]), float(fast.iloc[-2])
    if f > s and prev <= pf and c > f:
        return {"signal":"BUY","reason":"EMA20 above EMA50; closed candle reclaimed EMA20 after pullback","ema20":round(f,8),"ema50":round(s,8)}
    if f < s and prev >= pf and c < f:
        return {"signal":"SELL","reason":"EMA20 below EMA50; closed candle rejected EMA20 after pullback","ema20":round(f,8),"ema50":round(s,8)}
    return {"signal":"WAIT","reason":"No confirmed EMA20 pullback-and-reclaim/rejection","ema20":round(f,8),"ema50":round(s,8)}
