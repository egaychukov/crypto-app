from tests.tasks.data import EXPECTED_VALID_COINS, ETL_PROCESSED, LAST_UPDATED

JSON_COINS: list[str] = EXPECTED_VALID_COINS

EXPECTED_LOAD_COINS: list[dict] = [
    {
        "id": "bitcoin",
        "code": "btc",
        "name": "Bitcoin",
        "current_price": 50_000.0,
        "market_cap": 1_000_000_000_000.0,
        "last_updated": LAST_UPDATED,
        "etl_processed": ETL_PROCESSED,
    },
    {
        "id": "ethereum",
        "code": "eth",
        "name": "Ethereum",
        "current_price": 3_000.0,
        "market_cap": 400_000_000_000.0,
        "last_updated": LAST_UPDATED,
        "etl_processed": ETL_PROCESSED,
    },
]
