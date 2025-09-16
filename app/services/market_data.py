import time
from typing import Dict, Any, Optional
import pandas as pd
import yfinance as yf
from app.core.config import settings

VALID_INTERVALS = {"1m","2m","5m","15m","30m","60m","90m","1h","1d","5d","1wk","1mo","3mo"}

def _symbol_with_exchange(symbol: str) -> str:
    if symbol.endswith(".NS") or symbol.endswith(".BO") or symbol.endswith(".NSE") or symbol.endswith(".BSE"):
        return symbol
    return symbol + settings.DEFAULT_EXCHANGE_SUFFIX

def fetch_history(symbol: str, period: str = "1mo", interval: str = "1d") -> Dict[str, Any]:
    if interval not in VALID_INTERVALS:
        interval = "1d"

    ysym = _symbol_with_exchange(symbol)
    last_err: Optional[str] = None

    for attempt in range(1, settings.MAX_RETRIES + 1):
        try:
            df = yf.download(ysym, period=period, interval=interval, progress=False)
            if isinstance(df, pd.DataFrame) and not df.empty:
                df = df.reset_index()
                df["Date"] = pd.to_datetime(df["Date"]).astype(str)
                records = df[["Date","Open","High","Low","Close","Adj Close","Volume"]].to_dict(orient="records")
                return {"symbol": ysym, "period": period, "interval": interval, "data": records}
            last_err = "Empty dataframe from provider"
        except Exception as e:
            last_err = str(e)
        time.sleep(0.5 * attempt)

    if settings.DEMO_MODE:
        demo = [
            {"Date":"2024-01-01","Open":100,"High":105,"Low":98,"Close":103,"Adj Close":103,"Volume":123456},
            {"Date":"2024-01-02","Open":103,"High":110,"Low":101,"Close":108,"Adj Close":108,"Volume":234567},
        ]
        return {"symbol": ysym, "period": period, "interval": interval, "data": demo, "note":"DEMO_MODE fallback used"}

    return {"symbol": ysym, "period": period, "interval": interval, "data": [], "error": last_err or "Unknown error"}

def fetch_options(symbol: str) -> Dict[str, Any]:
    ysym = _symbol_with_exchange(symbol)
    try:
        tk = yf.Ticker(ysym)
        expiries = tk.options or []
        chains = []
        for exp in expiries[:2]:  # cap to 2 expiries for speed
            try:
                oc = tk.option_chain(exp)
                calls = oc.calls.fillna(0).to_dict(orient="records")
                puts = oc.puts.fillna(0).to_dict(orient="records")
                chains.append({"expiry": exp, "calls": calls, "puts": puts})
            except Exception:
                continue

        if chains:
            return {"symbol": ysym, "chains": chains}

        if settings.DEMO_MODE:
            return {
                "symbol": ysym,
                "chains": [{
                    "expiry": "2025-09-25",
                    "calls": [{"contractSymbol":"DEMO-CALL","strike":2000,"lastPrice":12.5,"openInterest":150}],
                    "puts":  [{"contractSymbol":"DEMO-PUT","strike":2000,"lastPrice":10.2,"openInterest":120}],
                }],
                "note":"DEMO_MODE fallback used"
            }
        return {"symbol": ysym, "chains": [], "error": "No options data"}
    except Exception as e:
        return {"symbol": ysym, "chains": [], "error": str(e)}
