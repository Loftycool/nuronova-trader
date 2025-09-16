from datetime import datetime, timedelta
import yfinance as yf
import pandas as pd

def _next_thu(d=None):
    d = d or datetime.utcnow().date()
    k = (3 - d.weekday()) % 7
    return d + timedelta(days=7 if k==0 else k)

def _rsi(s, n=14):
    d = s.diff()
    up = (d.where(d>0,0)).rolling(n).mean()
    dn = (-d.where(d<0,0)).rolling(n).mean()
    rs = up/(dn+1e-9); return 100 - (100/(1+rs))

def _macd(s, fast=12, slow=26, sig=9):
    ef = s.ewm(span=fast, adjust=False).mean()
    es = s.ewm(span=slow, adjust=False).mean()
    m = ef-es; sg = m.ewm(span=sig, adjust=False).mean()
    return m, sg, m-sg

def _round_strike(px, sym):
    step = 50 if sym.upper()=="NIFTY" else 100
    return int(round(px/step)*step)

def fo_signal(underlying="NIFTY", mode="conservative", interval="5m"):
    tick = {"NIFTY":"^NSEI","BANKNIFTY":"^NSEBANK"}.get(underlying.upper(), "^NSEI")
    period = "5d" if interval in ("1m","2m","5m") else "30d"
    df = yf.download(tick, period=period, interval=interval, progress=False)
    if df is None or df.empty: return {"error":"No data","underlying":underlying}
    close = df["Close"].dropna()
    rsi = _rsi(close).fillna(50)
    m,sg,h = _macd(close); m,sg,h = m.fillna(0),sg.fillna(0),h.fillna(0)
    ema20 = close.ewm(span=20, adjust=False).mean().bfill()

    px = float(close.iloc[-1]); r = float(rsi.iloc[-1])
    m1,sg1 = float(m.iloc[-1]), float(sg.iloc[-1])
    m2,sg2 = float(m.iloc[-2]), float(sg.iloc[-2])
    up = (m1>sg1 and m2<=sg2); dn = (m1<sg1 and m2>=sg2)

    if mode=="aggressive":
        action = "CALL" if (r>52 and (up or px>float(ema20.iloc[-1]))) else ("PUT" if (r<48 and (dn or px<float(ema20.iloc[-1]))) else "HOLD")
        sl,tg = 15,30
    else:
        action = "CALL" if (r>55 and up) else ("PUT" if (r<45 and dn) else "HOLD")
        sl,tg = 20,40

    strike = _round_strike(px, underlying); exp = _next_thu().strftime("%Y-%m-%d")
    return {
        "underlying": underlying.upper(), "spot": round(px,2), "action": action,
        "strike": strike, "expiry": exp, "timeframe":"Intraday",
        "interval": interval, "mode": mode,
        "reasons": [f"RSI {r:.1f}"] + (["MACD cross"] if action!="HOLD" else ["No clean setup"]),
        "sl_pct": sl, "target_pct": tg
    }
