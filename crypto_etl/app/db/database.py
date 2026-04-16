from contextlib import contextmanager

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from ..core.config import settings


engine = create_engine(settings.DB_CONNECTION_STRING, echo=True)


class Base(DeclarativeBase):
    pass


SessionLocal = sessionmaker(engine)


@contextmanager
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
