from datetime import datetime

from sqlalchemy.orm import mapped_column, Mapped

from ..db.database import Base


class Coin(Base):
    __tablename__ = "coins_by_max_cap"
    
    snapshot_id: Mapped[int] = mapped_column(primary_key=True)
    id: Mapped[str] = mapped_column(primary_key=True)
    code: Mapped[str]
    name: Mapped[str]
    current_price: Mapped[float]
    market_cap: Mapped[float]
    last_updated: Mapped[datetime]
    etl_processed: Mapped[datetime]
