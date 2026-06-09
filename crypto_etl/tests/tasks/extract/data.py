from coingecko_sdk.types.coins.market_get_response import MarketGetResponseItem

from tests.tasks.data import LAST_UPDATED

GECKO_RESPONSE: list[MarketGetResponseItem] = [
    MarketGetResponseItem(
        id="bitcoin",
        symbol="btc",
        name="Bitcoin",
        current_price=50_000.0,
        market_cap=1_000_000_000_000.0,
        last_updated=LAST_UPDATED,
    ),
    MarketGetResponseItem(
        id="ethereum",
        symbol="eth",
        name="Ethereum",
        current_price=3_000.0,
        market_cap=400_000_000_000.0,
        last_updated=LAST_UPDATED,
    ),
]
