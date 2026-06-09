from datetime import datetime
from collections.abc import Iterator

import pytest
import time_machine

from app.schemas.coin import RawCoinData
from tests.tasks.transform import data
from tests.tasks.data import ETL_PROCESSED


@pytest.fixture
def task_path() -> str:
    return "app.tasks.transform"


@pytest.fixture()
def frozen_time() -> Iterator[datetime]:
    with time_machine.travel(ETL_PROCESSED, tick=False):
        yield ETL_PROCESSED


@pytest.fixture
def valid_coins() -> tuple[list[RawCoinData], list[str]]:
    return data.VALID_RAW_COINS, data.EXPECTED_VALID_COINS


@pytest.fixture
def partially_valid_coins() -> tuple[list[RawCoinData], list[str]]:
    return data.PARTIALLY_VALID_RAW_COINS, data.EXPECTED_PARTIALLY_VALID_COINS
