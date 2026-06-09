from datetime import datetime
from typing import TypedDict

from pydantic import BaseModel


class RawCoinData(TypedDict, total=False):
    id: str | None
    code: str | None
    name: str | None
    current_price: float | None
    market_cap: float | None
    last_updated: str | None


class Coin(BaseModel):
    id: str
    code: str
    name: str
    current_price: float
    market_cap: float
    last_updated: datetime
    etl_processed: datetime
