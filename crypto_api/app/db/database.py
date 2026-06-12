from collections.abc import Iterator

from sqlalchemy.orm import DeclarativeBase, sessionmaker, Session
from sqlalchemy import create_engine

from ..core.config import settings

engine = create_engine(settings.COIN_DB_URL)
SessionLocal = sessionmaker(engine)


def get_db() -> Iterator[Session]:
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


class Base(DeclarativeBase):
    pass
