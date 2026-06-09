import pytest
from pytest_mock import MockerFixture, MockType


@pytest.fixture
def redis_mock(mocker: MockerFixture) -> MockType:
    return mocker.patch("app.services.gen.redis_client")
