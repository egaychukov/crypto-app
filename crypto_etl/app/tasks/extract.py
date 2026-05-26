import logging
import coingecko_sdk
from celery import shared_task, Task
from coingecko_sdk.types.coins.market_get_response import MarketGetResponseItem

from ..core.config import settings
from ..core.errors import AppError
from ..schemas.coin import RawCoinData
from ..services.gen import verify_current
from ..clients.coingecko import get_gecko_client
from ..utils.backoff import get_backoff_countdown


logger = logging.getLogger(__name__)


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
        attempt = self.request.retries + 1
        logger.info("Starting extract (attempt %s)", attempt)

        client = get_gecko_client()
        gecko_coins = client.get_top_market_cap_coins()
        verify_current(generation)
        logger.info("Fetched top coins by market cap from CoinGecko")

        serializable_coins = [to_raw_coin_data(gecko_coin) for gecko_coin in gecko_coins]
        verify_current(generation)
        logger.info("Converted %s coins to serializable format", len(serializable_coins))

        logger.info("Extract completed (attempt %s)", attempt)
        return serializable_coins

    except (coingecko_sdk.APIConnectionError, coingecko_sdk.InternalServerError):
        countdown = get_backoff_countdown(
            attempt=self.request.retries,
            base_seconds=settings.EXTRACT_CONNECTION_BACKOFF_BASE,
            max_seconds=settings.EXTRACT_CONNECTION_BACKOFF_MAX,
        )
        if self.request.retries < self.max_retries:
            logger.warning(
                "CoinGecko connection issues. Retrying in %s seconds",
                countdown,
            )
        self.retry(
            exc=AppError("CoinGecko temporarily unavailable"),
            countdown=countdown,
        )

    except coingecko_sdk.RateLimitError:
        if self.request.retries < self.max_retries:
            logger.warning(
                "CoinGecko rate limit reached. Retrying in %s seconds",
                settings.EXTRACT_RATELIMIT_RETRY_DELAY,
            )
        self.retry(
            exc=AppError("CoinGecko rate limited"),
            countdown=settings.EXTRACT_RATELIMIT_RETRY_DELAY,
        )

    except (coingecko_sdk.AuthenticationError, coingecko_sdk.PermissionDeniedError) as ex:
        raise AppError("CoinGecko access denied") from ex
