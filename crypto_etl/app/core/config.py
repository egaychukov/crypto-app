from typing import Literal, Annotated

from pydantic import Field, NonNegativeInt, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # gecko settings
    GECKO_API_KEY: str
    GECKO_ENV: Literal["demo", "pro"]
    GECKO_FLOAT_PRECISION: Annotated[int, Field(ge=0, le=18)]

    # celery settings
    CELERY_BROKER_DB: str
    CELERY_BACKEND_DB: str

    def _redis_url(self, db: str) -> str:
        return (
            f"redis://{self.CRYPTO_ETL_REDIS_HOST}:{self.CRYPTO_ETL_REDIS_PORT}/{db}"
        )

    @computed_field
    @property
    def CELERY_BROKER_URL(self) -> str:
        return self._redis_url(self.CELERY_BROKER_DB)

    @computed_field
    @property
    def CELERY_BACKEND_URL(self) -> str:
        return self._redis_url(self.CELERY_BACKEND_DB)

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
    LOAD_MAX_RETRIES: NonNegativeInt
    LOAD_CONNECTION_BACKOFF_BASE: NonNegativeInt
    LOAD_CONNECTION_BACKOFF_MAX: NonNegativeInt

    # coin database
    COIN_DB_PASSWORD: str
    COIN_DB_USER: str
    COIN_DB_NAME: str
    COIN_DB_HOST: str
    COIN_DB_PORT: int

    @computed_field
    @property
    def COIN_DB_STRING(self) -> str:
        return (
            f"postgresql://{self.COIN_DB_USER}:{self.COIN_DB_PASSWORD}"
            f"@{self.COIN_DB_HOST}:{self.COIN_DB_PORT}/{self.COIN_DB_NAME}"
        )

    # logging
    LOG_LEVEL: str

    model_config = SettingsConfigDict(
        env_file="../.env",
        env_file_encoding="utf-8",
    )


settings = Settings()
