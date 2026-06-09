import logging

from ..db.redis import redis_client
from ..core.errors import AppError

logger = logging.getLogger(__name__)
CURRENT_GEN_KEY = "current_generation"


def get_next_gen() -> int:
    new_gen_number = redis_client.incr(CURRENT_GEN_KEY)
    logger.info("New generation issued (gen %s)", new_gen_number)
    return new_gen_number


def verify_current(gen: int) -> None:
    result = redis_client.get(CURRENT_GEN_KEY)
    if not result:
        raise AppError(
            "Cannot verify generation: "
            "no generation has been created yet"
        )
    if int(result) != gen:
        raise AppError(
            f"This pipeline run is stale (generation {gen}); "
            "a newer run has replaced it."
        )
    logger.debug("Generation %s is current", gen)
