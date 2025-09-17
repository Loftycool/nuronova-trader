import os
import pandas as pd
import numpy as np
import yfinance as yf

NSE_SUFFIX = ".NS"
INDEX_MAP = {"NIFTY": "^NSEI", "BANKNIFTY": "^NSEBANK"}

# Demo-only mode flag
DEMO_ONLY = os.getenv("DEMO_ONLY", "0") == "1"

def _ensure_symbol(sym: str) -> str:
    sym = sym.strip().upper()
    if sym in INDEX_MAP:
        return INDEX_MAP[sym]
    if sym.startswith("^"):
        return sym
    if not sym.endswith(NSE_SUFFIX):
        return sym + NSE_SUFFIX
    return sym

def _demo_gen_params(period: str, interval: str):
    """Return (points, freq) for demo series based on requested period/interval."""
    p = (period or "").lower()
    i = (interval or "").lower()
    # Intraday
    if "15m" in i:
        return 120, "15min"
    if "5m" in i:
        return 180, "5min"
    # Daily
    if "6mo" in p:
        return 180, "D"
    if "3mo" in p:
        return 90, "D"
    if "1mo" in p or "30d" in p:
        return 30, "D"
    if "5d" in p:
        return 7, "D"
    return 30, "D"

def _demo_prices(points=30, freq="D", start_price=100.0, seed=7):
    """Generate random-walk OHLC for demo mode."""
    rng = pd.date_range(end=pd.Timestamp.utcnow(), periods=points, freq=freq)
    rs = np.random.default_rng(seed)
    closes = [start_price]
    for _ in range(points - 1):
        closes.append(closes[-1] * (1 + rs.normal(0, 0.01)))
    closes = pd.Series(closes, index=rng)
    highs = closes * (1 + rs.random(len(closes)) * 0.01)
    lows  = closes * (1 - rs.random(len(closes)) * 0.01)
    opens = closes.shift(1).fillna(closes.iloc[0])
    vols  = rs.integers(100_000, 200_000, size=len(closes))
    df = pd.DataFrame({"Open": opens, "High": highs, "Low": lows,
                       "Close": closes, "Volume": vols}, index=rng)
    return df

def fetch_price_history(symbol: str, period: str = "1mo", interval: str = "1d") -> pd.DataFrame:
    s = _ensure_symbol(symbol)

    # Demo-only mode: skip Yahoo entirely
    if DEMO_ONLY:
        points, freq = _demo_gen_params(period, interval)
        return _demo_prices(points=points, freq=freq, start_price=100.0)

    # Try Yahoo first
    try:
        df = yf.download(
            tickers=s,
            period=period,
            interval=interval,
            auto_adjust=True,
            progress=False,
            threads=False,
        )
        if df is not None and not df.empty:
            return df
    except Exception:
        pass

    # Fallback demo if Yahoo fails
    points, freq = _demo_gen_params(period, interval)
    return _demo_prices(points=points, freq=freq, start_price=100.0)
