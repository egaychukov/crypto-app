import sqlalchemy.exc

import pytest
from pytest_mock import MockerFixture, MockType

from app.core.config import settings
from app.core.errors import AppError
from app.tasks.load import load
from app.utils.backoff import get_backoff_countdown
from tests.tasks.load.data import EXPECTED_LOAD_COINS
from tests.types import VerifyCurrentSetup


def _rows_from_insert_stmt(stmt) -> list[dict]:
    return [
        {column.key: value for column, value in row.items()}
        for row in stmt._multi_values[0]
    ]


def test_load_successfully_loads_data(
    json_coins: list[str],
    mock_verify_current: VerifyCurrentSetup,
    mock_db_session: MockType,
) -> None:
    # Arrange
    generation = 5
    verify_current_mock = mock_verify_current()

    # Act
    load.run(json_coins, generation)

    # Assert
    verify_current_mock.assert_called_with(generation)
    mock_db_session.execute.assert_called_once()
    mock_db_session.commit.assert_called_once()

    insert_stmt = mock_db_session.execute.call_args.args[0]
    assert _rows_from_insert_stmt(insert_stmt) == EXPECTED_LOAD_COINS


def test_load_raises_on_generation_stale(
    json_coins: list[str],
    mock_verify_current: VerifyCurrentSetup,
    mock_db_session: MockType,
) -> None:
    # Arrange
    generation = 5
    verify_current_mock = mock_verify_current(
        AppError(
            f"This pipeline run is stale (generation {generation}); "
            "a newer run has replaced it."
        )
    )

    # Act
    with pytest.raises(AppError, match="stale"):
        load.run(json_coins, generation)

    # Assert
    verify_current_mock.assert_called_once_with(generation)
    mock_db_session.execute.assert_not_called()
    mock_db_session.commit.assert_not_called()


def test_load_raises_app_error_when_no_coins_received(
    mock_verify_current: VerifyCurrentSetup,
    mock_db_session: MockType,
) -> None:
    # Arrange
    generation = 5
    verify_current_mock = mock_verify_current()

    # Act
    with pytest.raises(AppError, match="empty"):
        load.run([], generation)

    # Assert
    verify_current_mock.assert_called_with(generation)
    mock_db_session.execute.assert_not_called()
    mock_db_session.commit.assert_not_called()


def test_load_raises_app_error_when_validation_fails(
    mock_verify_current: VerifyCurrentSetup,
    mock_db_session: MockType,
) -> None:
    # Arrange
    generation = 5
    invalid_json_coins = ['{"id": "bitcoin"}']
    verify_current_mock = mock_verify_current()

    # Act
    with pytest.raises(AppError, match="validation"):
        load.run(invalid_json_coins, generation)

    # Assert
    verify_current_mock.assert_called_with(generation)
    mock_db_session.execute.assert_not_called()
    mock_db_session.commit.assert_not_called()


def test_load_raises_app_error_on_sql_error(
    json_coins: list[str],
    mock_verify_current: VerifyCurrentSetup,
    mock_db_session: MockType,
) -> None:
    # Arrange
    generation = 5
    verify_current_mock = mock_verify_current()
    mock_db_session.execute.side_effect = sqlalchemy.exc.IntegrityError(
        "INSERT",
        {},
        Exception("duplicate key"),
    )

    # Act
    with pytest.raises(AppError, match="Data error in database"):
        load.run(json_coins, generation)

    # Assert
    verify_current_mock.assert_called_with(generation)
    mock_db_session.execute.assert_called_once()
    mock_db_session.commit.assert_not_called()


def test_load_retries_on_database_connection_error(
    mocker: MockerFixture,
    json_coins: list[str],
    mock_verify_current: VerifyCurrentSetup,
    mock_db_session: MockType,
) -> None:
    # Arrange
    generation = 5
    retry_attempt = 0

    verify_current_mock = mock_verify_current()
    mock_db_session.execute.side_effect = sqlalchemy.exc.OperationalError(
        "INSERT",
        {},
        Exception("connection refused"),
    )

    mocker.patch.object(load.request, "retries", retry_attempt)
    retry_mock = mocker.patch.object(load, "retry")

    expected_countdown = get_backoff_countdown(
        attempt=retry_attempt,
        base_seconds=settings.LOAD_CONNECTION_BACKOFF_BASE,
        max_seconds=settings.LOAD_CONNECTION_BACKOFF_MAX,
    )

    # Act
    load.run(json_coins, generation)

    # Assert
    retry_mock.assert_called_once()
    call_kwargs = retry_mock.call_args.kwargs
    assert call_kwargs["countdown"] == expected_countdown
    assert isinstance(call_kwargs["exc"], AppError)
    assert str(call_kwargs["exc"]) == "Database temporarily unavailable"
    mock_db_session.commit.assert_not_called()
    verify_current_mock.assert_called_with(generation)
