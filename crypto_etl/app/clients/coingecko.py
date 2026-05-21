from coingecko_sdk import Coingecko

from ..core.config import settings, Settings


client = Coingecko(
    environment=settings.GECKO_ENV,
    max_retries=0,
)


match settings.GECKO_ENV:
    case "demo":
        client.demo_api_key = settings.GECKO_API_KEY
    case "pro":
        client.pro_api_key = settings.GECKO_API_KEY


class GeckoClient:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def get_top_market_cap_coins(
        self,
        per_page: int = 100,
        page: int = 1,
    ):
        return client.coins.markets.get(
            vs_currency="usd",
            order="market_cap_desc",
            page=page,
            per_page=per_page,
            precision=self.settings.GECKO_FLOAT_PRECISION,
        )


def get_gecko_client() -> GeckoClient:
    return GeckoClient(settings)
