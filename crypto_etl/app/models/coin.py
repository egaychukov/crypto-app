from datetime import datetime

from sqlalchemy import PrimaryKeyConstraint
from sqlalchemy.orm import Mapped

from ..db.database import Base


class Coin(Base):
    __tablename__ = "coins_by_max_cap"
    __table_args__ = (
        PrimaryKeyConstraint("snapshot_id", "id"),
    )

    snapshot_id: Mapped[int]
    id: Mapped[str]
    code: Mapped[str]
    name: Mapped[str]
    current_price: Mapped[float]
    market_cap: Mapped[float]
    last_updated: Mapped[datetime]
    etl_processed: Mapped[datetime]
