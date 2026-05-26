from typing import Literal, Annotated

from pydantic import Field, NonNegativeInt
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # gecko settings
    GECKO_API_KEY: str
    GECKO_ENV: Literal["demo", "pro"]
    GECKO_FLOAT_PRECISION: Annotated[int, Field(ge=0, le=18)]

    # celery settings
    CELERY_BROKER_URL: str
    CELERY_BACKEND_URL: str

    # redis settings
    CRYPTO_ETL_REDIS_HOST: str
    CRYPTO_ETL_REDIS_PORT: int
    CRYPTO_ETL_REDIS_DB: int

    # extract settings
    EXTRACT_MAX_RETRIES: NonNegativeInt
    EXTRACT_CONNECTION_BACKOFF_BASE: NonNegativeInt
    EXTRACT_CONNECTION_BACKOFF_MAX: NonNegativeInt
    EXTRACT_RATELIMIT_RETRY_DELAY: NonNegativeInt

    # transform settings
    TRANSFORM_FAIL_THRESHOLD_PERCENTS: NonNegativeInt
    TRANSFORM_GEN_CHECK_PERIOD: NonNegativeInt

    # load settings
    DB_CONNECTION_STRING: str
    LOAD_MAX_RETRIES: NonNegativeInt
    LOAD_CONNECTION_BACKOFF_BASE: NonNegativeInt
    LOAD_CONNECTION_BACKOFF_MAX: NonNegativeInt

    # logging
    LOG_LEVEL: str

    model_config = SettingsConfigDict(
        env_file="../../.env",
        env_file_encoding="utf-8",
    )


settings = Settings()
