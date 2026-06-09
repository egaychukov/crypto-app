from typing import Any

import pytest
from pytest_mock import MockType, MockerFixture

from tests.types import VerifyCurrentSetup


@pytest.fixture
def mock_verify_current(task_path: str, mocker: MockerFixture) -> VerifyCurrentSetup:
    def _setup(side_effect: Any = None) -> MockType:
        verify_mock = mocker.patch(f"{task_path}.verify_current")
        if side_effect is not None:
            verify_mock.side_effect = side_effect
        return verify_mock
    return _setup
