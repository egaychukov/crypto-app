from pydantic import BaseModel, NonNegativeInt, ConfigDict


class Coin(BaseModel):
    id: str
    code: str
    name: str
    current_price: float
    market_cap: float

    model_config = ConfigDict({
        "from_attributes": True,
    })


class CoinTopRequest(BaseModel):
    n: NonNegativeInt
