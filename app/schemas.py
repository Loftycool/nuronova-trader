from datetime import datetime
from typing import Optional, List, Literal
from pydantic import BaseModel, EmailStr, Field

# Auth
class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6)

class UserOut(BaseModel):
    id: int
    email: EmailStr
    class Config:
        from_attributes = True

class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"

# Trades
class TradeIn(BaseModel):
    symbol: str
    side: Literal["BUY", "SELL"]
    qty: int = Field(gt=0)
    price: float = Field(gt=0)

class TradeOut(BaseModel):
    id: int
    symbol: str
    side: str
    qty: int
    price: float
    ts: datetime
    class Config:
        from_attributes = True

class PositionOut(BaseModel):
    symbol: str
    qty: int
    avg_price: float

# Prices / F&O
class HistoryQuery(BaseModel):
    symbol: str
    period: str = "1mo"
    interval: str = "1d"
