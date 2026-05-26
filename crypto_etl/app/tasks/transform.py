import logging
from datetime import datetime
from zoneinfo import ZoneInfo

import pydantic
from celery import shared_task

from ..core.errors import AppError
from ..core.config import settings
from ..services.gen import verify_current
from ..schemas.coin import RawCoinData, Coin


logger = logging.getLogger(__name__)


@shared_task(
    max_retries=0,
)
def transform(
    raw_coins: list[RawCoinData],
    generation: int
) -> list[str]:
    if not raw_coins:
        raise AppError("Transform aborted: raw coin list is empty")
    
    verify_current(generation)
    logger.info("Starting transform")

    processed_coins = []
    for (index, raw_coin) in enumerate(raw_coins):
        try:
            if raw_coin["last_updated"]:
                last_updated = datetime.fromisoformat(raw_coin["last_updated"])
            else:
                raise ValueError("Each raw coin must include a non-empty last_updated timestamp")

            coin = Coin.model_validate({
                **raw_coin,
                "last_updated": last_updated,
                "etl_processed": datetime.now(ZoneInfo("UTC")),
            })
            processed_coins.append(coin.model_dump_json())

        except (pydantic.ValidationError, ValueError, TypeError, KeyError):
            continue

        finally:
            if index % settings.TRANSFORM_GEN_CHECK_PERIOD == 0:
                verify_current(generation)
        
    failure_rate_percent = 100 - (len(processed_coins) / len(raw_coins) * 100)
    if failure_rate_percent >= settings.TRANSFORM_FAIL_THRESHOLD_PERCENTS:
        raise AppError(
            f"Transform failed: {failure_rate_percent:.1f}% of rows invalid or skipped "
            f"(limit {settings.TRANSFORM_FAIL_THRESHOLD_PERCENTS}%). "
            f"Valid: {len(processed_coins)} / {len(raw_coins)}"
        )

    verify_current(generation)
    logger.info("Transform completed: %.1f%% of rows invalid", failure_rate_percent)

    return processed_coins
