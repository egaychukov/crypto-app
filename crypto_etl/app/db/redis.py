import redis

from ..core.config import settings


redis_client = redis.Redis(
    host=settings.CRYPTO_ETL_REDIS_HOST,
    port=settings.CRYPTO_ETL_REDIS_PORT,
    db=settings.CRYPTO_ETL_REDIS_DB,
    decode_responses=True,
)
