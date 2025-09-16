from fastapi import APIRouter, Query
from app.services.market import fetch_history

router = APIRouter(prefix="/prices", tags=["Prices"])

@router.get("/history")
def get_history(
    symbol: str,
    period: str = Query("1mo", pattern="^(1d|5d|1mo|3mo|6mo|1y|2y|5y|10y|ytd|max)$"),
    interval: str = Query("1d"),
):
    return fetch_history(symbol, period, interval)
