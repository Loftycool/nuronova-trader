from typing import List, Dict
import math
import numpy as np
from app.services import fetch_price_history

def _sma(vals, n):
    if len(vals) < n: return float("nan")
    return float(np.mean(vals[-n:]))

def _rsi(vals, n=14):
    if len(vals) < n+1: return float("nan")
    gains, losses = [], []
    for i in range(-n, 0):
        ch = vals[i] - vals[i-1]
        (gains if ch >= 0 else losses).append(abs(ch))
    ag = sum(gains)/max(len(gains),1)
    al = sum(losses)/max(len(losses),1)
    if al == 0: return 100.0
    rs = ag/al
    return 100 - 100/(1+rs)

def _pos_size(capital, entry, stop, max_frac=0.2, risk_frac=0.01):
    risk_amt = capital * risk_frac
    per_unit = abs(entry - stop) or 1.0
    qty = max(1, int(risk_amt / per_unit))
    cap_qty = int((capital * max_frac) / max(entry, 1))
    return max(1, min(qty, cap_qty))

def _risk_note(e, s, t):
    rr = abs(t-e)/max(abs(e-s), 1e-8)
    return f"Risk/Reward ~{rr:.2f}. Stop strict rakho, over-leverage mat karo."

def build_intraday(capital: float) -> List[Dict]:
    universe = ["RELIANCE", "TCS", "INFY", "HDFCBANK", "ICICIBANK", "SBIN"]
    items = []
    for sym in universe:
        df = fetch_price_history(sym, period="5d", interval="15m")
        if df is None or df.empty or len(df) < 30: 
            continue
        closes = list(df["Close"].values)
        sma10, sma20, rsi = _sma(closes,10), _sma(closes,20), _rsi(closes,14)
        if any(map(math.isnan, [sma10, sma20, rsi])): 
            continue
        last = float(closes[-1])
        if sma10 > sma20 and rsi > 50:
            action, entry, stop, target = "BUY", last, last*0.99, last*1.01
            conf = min(0.9, 0.5 + 0.4*((rsi-50)/50))
        elif sma10 < sma20 and rsi < 50:
            action, entry, stop, target = "SELL", last, last*1.01, last*0.99
            conf = min(0.9, 0.5 + 0.4*((50-rsi)/50))
        else:
            continue
        qty = _pos_size(capital, entry, stop)
        items.append({
            "segment":"EQUITY","symbol":sym,"action":action,
            "entry":round(entry,2),"stoploss":round(stop,2),"target":round(target,2),
            "horizon":"INTRADAY",
            "reason":f"SMA10 vs SMA20 + RSI {rsi:.1f}. Quick scalp try karo.",
            "risk_note":_risk_note(entry,stop,target),
            "position_size":int(qty),"confidence":round(conf,2),"alert": conf>=0.7
        })
    # Simple F&O placeholder (index trend → CALL/PUT)
    for idx, step in [("NIFTY",50),("BANKNIFTY",100)]:
        df = fetch_price_history(idx, period="5d", interval="15m")
        if df is None or df.empty or len(df) < 30: 
            continue
        closes = list(df["Close"].values)
        sma10, sma20 = _sma(closes,10), _sma(closes,20)
        last = float(closes[-1])
        action = "CALL" if sma10 > sma20 else "PUT"
        strike = int(round(last/step)*step)
        premium = max(1.0, last*0.01)
        stop, target = premium*0.75, premium*1.5
        qty = max(1, int((capital*0.1)/premium))
        items.append({
            "segment":"FNO","symbol":f"{idx} {strike} {action}","action":action,
            "entry":round(premium,2),"stoploss":round(stop,2),"target":round(target,2),
            "horizon":"INTRADAY","reason":f"{idx} trend-based {action}. ATM strike approx.",
            "risk_note":"Options high risk hoti hain. Premium decay dhyan me rakho.",
            "position_size":int(qty),"confidence":0.7,"alert":True
        })
    return items

def build_swing(capital: float) -> List[Dict]:
    universe = ["RELIANCE","TCS","INFY","HDFCBANK","ICICIBANK","SBIN"]
    items = []
    for sym in universe:
        df = fetch_price_history(sym, period="6mo", interval="1d")
        if df is None or df.empty or len(df) < 60: 
            continue
        closes = list(df["Close"].values)
        sma20, sma50 = _sma(closes,20), _sma(closes,50)
        last = float(closes[-1])
        if math.isnan(sma20) or math.isnan(sma50): 
            continue
        if sma20 > sma50:
            action, entry, stop, target, conf = "BUY", last, last*0.93, last*1.12, 0.65
        else:
            action, entry, stop, target, conf = "SELL", last, last*1.07, last*0.88, 0.60
        qty = _pos_size(capital, entry, stop, max_frac=0.25)
        items.append({
            "segment":"EQUITY","symbol":sym,"action":action,
            "entry":round(entry,2),"stoploss":round(stop,2),"target":round(target,2),
            "horizon":"SWING_3M","reason":"SMA20 vs SMA50 trend. 3 month hold idea.",
            "risk_note":_risk_note(entry,stop,target),
            "position_size":int(qty),"confidence":conf,"alert": conf>=0.7
        })
    return items
