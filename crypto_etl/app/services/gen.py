from ..db.redis import redis_client
from ..core.errors import AppError


CURRENT_GEN_KEY = "current_generation"


def get_next_gen() -> int:
    return redis_client.incr(CURRENT_GEN_KEY)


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
