from pydantic import BaseModel
from typing import Optional

class WatchlistCreate(BaseModel):
    origin: str
    destination: str
    departure_date: str
    return_date: Optional[str] = None
    target_price: float
    email: str

class WatchlistOut(WatchlistCreate):
    id: int
    is_active: bool
    class Config:
        from_attributes = True

class PriceHistoryOut(BaseModel):
    id: int
    price: float
    checked_at: str
    class Config:
        from_attributes = True
