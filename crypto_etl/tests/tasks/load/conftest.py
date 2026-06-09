import pytest
from pytest_mock import MockType, MockerFixture

from tests.tasks.load import data


@pytest.fixture
def task_path() -> str:
    return "app.tasks.load"


@pytest.fixture
def json_coins() -> list[str]:
    return data.JSON_COINS


@pytest.fixture
def mock_db_session(mocker: MockerFixture) -> MockType:
    session = mocker.Mock()
    mocker.patch(
        "app.tasks.load.get_db",
        return_value=mocker.Mock(
            __enter__=mocker.Mock(return_value=session),
            __exit__=mocker.Mock(return_value=False),
        ),
    )
    return session
