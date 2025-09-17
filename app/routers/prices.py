from fastapi import APIRouter, HTTPException, Query
from app.services import fetch_price_history

router = APIRouter()

@router.get("/{symbol}")
def get_prices(symbol: str, period: str = Query("1mo"), interval: str = Query("1d")):
    df = fetch_price_history(symbol, period=period, interval=interval)
    if df is None or df.empty:
        raise HTTPException(status_code=404, detail="No data for symbol")
    out = []
    for idx, row in df.iterrows():
        out.append({
            "t": str(idx),
            "o": float(row["Open"]),
            "h": float(row["High"]),
            "l": float(row["Low"]),
            "c": float(row["Close"]),
            "v": float(row.get("Volume", 0.0)),
        })
    return {"symbol": symbol, "count": len(out), "bars": out}
