from fastapi import APIRouter, Query
from pydantic import BaseModel
from typing import List
from app.strategy import build_intraday, build_swing

router = APIRouter()

class Suggestion(BaseModel):
    segment: str
    symbol: str
    action: str
    entry: float
    stoploss: float
    target: float
    horizon: str
    reason: str
    risk_note: str
    position_size: int
    confidence: float
    alert: bool

class SuggestionResponse(BaseModel):
    count: int
    capital: float
    items: List[Suggestion]

@router.get("/intraday", response_model=SuggestionResponse)
def intraday(capital: float = Query(10000, ge=1000)):
    items = build_intraday(capital)
    return {"count": len(items), "capital": capital, "items": items}

@router.get("/swing", response_model=SuggestionResponse)
def swing(capital: float = Query(10000, ge=1000)):
    items = build_swing(capital)
    return {"count": len(items), "capital": capital, "items": items}
