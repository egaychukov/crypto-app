import pytest
from pytest_mock import MockType

from app.core.errors import AppError
from app.services.gen import get_next_gen, verify_current, CURRENT_GEN_KEY


def test_get_next_gen_returns_incr_value(redis_mock: MockType):
    # Arrange
    expected_value = 3
    redis_mock.incr.return_value = expected_value

    # Act
    actual_value = get_next_gen()

    # Assert
    assert actual_value == expected_value
    redis_mock.incr.assert_called_once_with(CURRENT_GEN_KEY)


def test_verify_current_succeeds_when_gen_matches(redis_mock: MockType):
    # Arrange
    current_gen = 5
    redis_mock.get.return_value = str(current_gen)

    # Act
    verify_current(current_gen)

    # Assert
    redis_mock.get.assert_called_once_with(CURRENT_GEN_KEY)


def test_verify_current_raises_when_gen_stale(redis_mock: MockType):
    # Arrange
    stale_gen, current_gen = 5, 6
    redis_mock.get.return_value = str(current_gen)

    # Act
    with pytest.raises(AppError, match="stale"):
        verify_current(stale_gen)

    # Assert
    redis_mock.get.assert_called_once_with(CURRENT_GEN_KEY)


def test_verify_current_when_db_returns_none(redis_mock: MockType):
    # Arrange
    current_gen = 5
    redis_mock.get.return_value = None

    # Act
    with pytest.raises(AppError, match="no generation has been created"):
        verify_current(current_gen)

    # Assert
    redis_mock.get.assert_called_once_with(CURRENT_GEN_KEY)
