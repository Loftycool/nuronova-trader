from fastapi import APIRouter
router = APIRouter(prefix="/decisions", tags=["decisions"])

@router.get("/history")
def history(symbol: str = "RELIANCE", period: str = "1mo", interval: str = "1d"):
    return {"symbol": symbol, "period": period, "interval": interval, "points": 120}

@router.get("/top-picks")
def top_picks(list_symbols: str = "RELIANCE,TCS,INFY,SBIN,HDFCBANK"):
    return {"picks": [{"symbol": s, "momentum": 0.8} for s in list_symbols.split(",")]}
