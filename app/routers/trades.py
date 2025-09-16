from fastapi import APIRouter, Depends
from app.security import get_current_email

router = APIRouter(prefix="/trades", tags=["trades"])

@router.get("/")
def list_trades(current: str = Depends(get_current_email)):
    return [{"id": 1, "symbol": "RELIANCE", "side": "BUY", "qty": 10, "price": 2500, "user": current}]

@router.post("/")
def place_trade(payload: dict, current: str = Depends(get_current_email)):
    return {"ok": True, "user": current, **payload}

@router.get("/positions")
def positions(current: str = Depends(get_current_email)):
    return [{"symbol": "RELIANCE", "qty": 10, "avg": 2500.0, "user": current}]
