from app.schemas.coin import RawCoinData
from tests.tasks.data import EXPECTED_VALID_COINS

VALID_RAW_COINS: list[RawCoinData] = [
    {
        "id": "bitcoin",
        "code": "btc",
        "name": "Bitcoin",
        "current_price": 50_000.0,
        "market_cap": 1_000_000_000_000.0,
        "last_updated": "2024-01-15T12:15:00Z",
    },
    {
        "id": "ethereum",
        "code": "eth",
        "name": "Ethereum",
        "current_price": 3_000.0,
        "market_cap": 400_000_000_000.0,
        "last_updated": "2024-01-15T12:15:00Z",
    },
]

PARTIALLY_VALID_RAW_COINS: list[RawCoinData] = [
    {**coin, "last_updated": "invalid"} 
    if index % 2 == 0 else {**coin}
    for (index, coin) in enumerate(VALID_RAW_COINS)
]

EXPECTED_PARTIALLY_VALID_COINS: list[str] = [
    coin for (index, coin) in enumerate(EXPECTED_VALID_COINS)
    if index % 2 != 0
]