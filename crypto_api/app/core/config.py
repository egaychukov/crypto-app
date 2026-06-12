from pydantic import computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    COIN_DB_USER: str
    COIN_DB_PASSWORD: str
    COIN_DB_HOST: str
    COIN_DB_PORT: int
    COIN_DB_NAME: str
    
    @computed_field
    @property
    def COIN_DB_URL(self) -> str:
        return (
            f"postgresql://{self.COIN_DB_USER}:{self.COIN_DB_PASSWORD}"
            f"@{self.COIN_DB_HOST}:{self.COIN_DB_PORT}/{self.COIN_DB_NAME}"
        )

    model_config = SettingsConfigDict(
        env_file="../.env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
