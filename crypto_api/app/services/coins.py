from typing import Annotated

from sqlalchemy import select, func
from fastapi import Depends

from ..db.database import Session, get_db
from ..models.coin import Coin as CoinModel
from ..schemas.coin import Coin as CoinResponse


class CoinService:
    def __init__(self, session: Session) -> None:
        self.session = session

    def get_top_n_coins_by_cap(self, n: int):
        latest_snapshot_id = select(
            func.max(CoinModel.snapshot_id)
        ).scalar_subquery()

        coins = self.session.scalars(
            select(CoinModel)
            .where(CoinModel.snapshot_id == latest_snapshot_id)
            .order_by(CoinModel.market_cap.desc())
            .limit(n)
        ).all()

        return [CoinResponse.model_validate(coin) for coin in coins]


def get_coin_service(
    session: Annotated[Session, Depends(get_db)],
) -> CoinService:
    return CoinService(session)
