from datetime import datetime
from zoneinfo import ZoneInfo

UTC = ZoneInfo("UTC")
LAST_UPDATED = datetime(2024, 1, 15, 12, 15, 0, tzinfo=UTC)
ETL_PROCESSED = datetime(2024, 1, 15, 12, 25, 0, tzinfo=UTC)

EXPECTED_VALID_COINS: list[str] = [
    (
        '{"id":"bitcoin","code":"btc","name":"Bitcoin",'
        '"current_price":50000.0,"market_cap":1000000000000.0,'
        '"last_updated":"2024-01-15T12:15:00Z",'
        '"etl_processed":"2024-01-15T12:25:00Z"}'
    ),
    (
        '{"id":"ethereum","code":"eth","name":"Ethereum",'
        '"current_price":3000.0,"market_cap":400000000000.0,'
        '"last_updated":"2024-01-15T12:15:00Z",'
        '"etl_processed":"2024-01-15T12:25:00Z"}'
    ),
]
