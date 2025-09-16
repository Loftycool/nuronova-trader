from fastapi import APIRouter
router = APIRouter(prefix="/fo", tags=["fo"])

@router.get("/signal")
def signal(underlying: str = "NIFTY", mode: str = "conservative", interval: str = "5m"):
    return {
        "underlying": underlying, "mode": mode, "interval": interval,
        "spot": 22345.5, "action": "BUY", "strike": 22350, "expiry": "Thu",
        "sl_pct": 0.8, "target_pct": 1.5, "timeframe": "same-day",
        "reasons": ["Trend up", "OI supports", "VWAP hold"],
    }

@router.get("/chain")
def chain(symbol: str = "RELIANCE"):
    return {"symbol": symbol, "oi": []}
