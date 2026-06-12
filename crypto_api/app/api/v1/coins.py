from typing import Annotated

from fastapi import APIRouter, Depends, Query

from ...schemas.coin import CoinTopRequest, Coin as CoinResponse
from ...services.coins import get_coin_service, CoinService

coin_router = APIRouter(
    prefix="/coins",
)


@coin_router.get("/")
def get_top_n_coins_by_cap(
    request: Annotated[CoinTopRequest, Query()],
    coin_service: Annotated[CoinService, Depends(get_coin_service)]
) -> list[CoinResponse]:
    return coin_service.get_top_n_coins_by_cap(request.n)
