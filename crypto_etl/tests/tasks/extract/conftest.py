from typing import Any

import pytest
from pytest_mock import MockerFixture, MockType
from coingecko_sdk.types.coins.market_get_response import MarketGetResponseItem

from tests.tasks.extract.data import GECKO_RESPONSE
from tests.types import GeckoClientSetup


@pytest.fixture
def task_path() -> str:
    return "app.tasks.extract"


@pytest.fixture
def gecko_response() -> list[MarketGetResponseItem]:
    return GECKO_RESPONSE


@pytest.fixture
def mock_gecko_client(task_path: str, mocker: MockerFixture) -> GeckoClientSetup:
    def _setup(side_effect: Any = None) -> tuple[MockType, MockType]:
        gecko_client_mock = mocker.Mock()
        if side_effect is not None:
            gecko_client_mock.get_top_market_cap_coins.side_effect = side_effect

        get_gecko_client_mock = mocker.patch(f"{task_path}.get_gecko_client")
        get_gecko_client_mock.return_value = gecko_client_mock

        return gecko_client_mock, get_gecko_client_mock
    return _setup
