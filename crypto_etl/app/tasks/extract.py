import coingecko_sdk
from celery import shared_task, Task
from coingecko_sdk.types.coins.market_get_response import MarketGetResponseItem

from ..core.config import settings
from ..core.errors import AppError
from ..schemas.coin import RawCoinData
from ..services.gen import verify_current
from ..clients.coingecko import get_gecko_client
from ..utils.backoff import get_backoff_countdown


def to_raw_coin_data(response: MarketGetResponseItem) -> RawCoinData:
    return {
        "id": response.id,
        "code": response.symbol,
        "name": response.name,
        "current_price": response.current_price,
        "market_cap": response.market_cap,
        "last_updated": response.last_updated.isoformat(),
    }


@shared_task(
    bind=True,
    max_retries=settings.EXTRACT_MAX_RETRIES,
)
def extract(self: Task, generation: int) -> list[RawCoinData]:
    try:
        verify_current(generation)

        client = get_gecko_client()
        gecko_coins = client.get_top_market_cap_coins()
        verify_current(generation)

        serializable_coins = [to_raw_coin_data(gecko_coin) for gecko_coin in gecko_coins]
        verify_current(generation)

        return serializable_coins

    except (coingecko_sdk.APIConnectionError, coingecko_sdk.InternalServerError):
        countdown = get_backoff_countdown(
            attempt=self.request.retries,
            base_seconds=settings.EXTRACT_CONNECTION_BACKOFF_BASE,
            max_seconds=settings.EXTRACT_CONNECTION_BACKOFF_MAX,
        )
        self.retry(exc=AppError("CoinGecko temporarily unavailable"), countdown=countdown)

    except coingecko_sdk.RateLimitError:
        self.retry(
            exc=AppError("CoinGecko rate limited"),
            countdown=settings.EXTRACT_RATELIMIT_RETRY_DELAY,
        )

    except (coingecko_sdk.AuthenticationError, coingecko_sdk.PermissionDeniedError) as ex:
        raise AppError("CoinGecko access denied") from ex
