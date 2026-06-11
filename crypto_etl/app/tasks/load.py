import logging

import pydantic
import sqlalchemy.exc
from celery import shared_task, Task

from ..db.database import get_db
from ..core.config import settings
from ..core.errors import AppError
from ..services.gen import verify_current
from ..models.coin import Coin as CoinModel
from ..schemas.coin import Coin as CoinSchema
from ..utils.backoff import get_backoff_countdown

logger = logging.getLogger(__name__)


@shared_task(
    bind=True,
    max_retries=settings.LOAD_MAX_RETRIES,
)
def load(
    self: Task,
    json_coins: list[str],
    generation: int
) -> None:
    try:
        verify_current(generation)
        if not json_coins:
            raise AppError("Load aborted: incoming coin list is empty")
        attempt = self.request.retries + 1
        logger.info("Starting load (attempt %s)", attempt)

        with get_db() as session:
            coins_to_add = []
            for json_coin in json_coins:
                coin = CoinSchema.model_validate_json(json_coin).model_dump() 
                coins_to_add.append(CoinModel(**coin, snapshot_id=generation))
            verify_current(generation)
            session.add_all(coins_to_add)
            session.commit()
        logger.info("Inserted %s coins into database", len(json_coins))

        logger.info("Load completed (attempt %s)", attempt)
                
    except pydantic.ValidationError as ex:
        raise AppError("Incoming data did not pass validation") from ex

    except sqlalchemy.exc.IntegrityError as ex:
        raise AppError("Data error in database") from ex

    except sqlalchemy.exc.OperationalError:
        countdown = get_backoff_countdown(
            attempt=self.request.retries,
            base_seconds=settings.LOAD_CONNECTION_BACKOFF_BASE,
            max_seconds=settings.LOAD_CONNECTION_BACKOFF_MAX,
        )
        if self.request.retries < self.max_retries:
            logger.warning(
                "Database connection issues. Retrying in %s seconds",
                countdown,
            )
        self.retry(
            exc=AppError("Database temporarily unavailable"),
            countdown=countdown,
        )
