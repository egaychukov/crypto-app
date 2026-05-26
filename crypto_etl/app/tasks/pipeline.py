import logging

from celery import shared_task

from .extract import extract
from .transform import transform
from .load import load
from ..core.errors import AppError
from ..services.gen import get_next_gen

logger = logging.getLogger(__name__)


@shared_task()
def run_etl_pipeline() -> None:
    current_generation = get_next_gen()

    try:
        (extract.s(current_generation) | 
        transform.s(current_generation) |
        load.s(current_generation)
        )()
    except AppError as ex:
        logger.error(
            "ETL pipeline failed (generation %s): %s",
            current_generation,
            ex,
        )
        raise
