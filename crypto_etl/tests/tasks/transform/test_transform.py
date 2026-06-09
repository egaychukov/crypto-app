import pytest
from pytest_mock import MockerFixture

from app.core.errors import AppError
from app.schemas.coin import RawCoinData
from app.tasks.transform import transform, settings
from tests.types import VerifyCurrentSetup


@pytest.mark.usefixtures("frozen_time")
def test_transform_success_with_all_valid_records(
    valid_coins: tuple[list[RawCoinData], list[str]],
    mock_verify_current: VerifyCurrentSetup,
) -> None:
    # Arrange
    generation = 5
    raw_coins, expected_coins = valid_coins
    verify_current_mock = mock_verify_current()

    # Act
    actual_coins = transform.run(raw_coins, generation)

    # Assert
    assert actual_coins == expected_coins
    verify_current_mock.assert_called_with(generation)


@pytest.mark.usefixtures("frozen_time")
def test_transform_success_with_invalid_records_below_failure_rate(
    partially_valid_coins: tuple[list[RawCoinData], list[str]],
    mock_verify_current: VerifyCurrentSetup,
    mocker: MockerFixture
) -> None:
    # Arrange
    generation = 5
    verify_current_mock = mock_verify_current()
    failure_threshold = 60

    raw_coins, expected_coins = partially_valid_coins
    mocker.patch.object(
        settings,
        "TRANSFORM_FAIL_THRESHOLD_PERCENTS",
        new=failure_threshold
    )

    # Act
    actual_coins = transform.run(raw_coins, generation)
    
    # Assert
    assert actual_coins == expected_coins
    verify_current_mock.assert_called_with(generation)


def test_transform_raises_app_error_when_no_raw_coins_passed(
    mock_verify_current: VerifyCurrentSetup,
) -> None:
    # Arrange
    generation = 5
    verify_current_mock = mock_verify_current()

    # Act
    with pytest.raises(AppError, match="empty"):
        transform.run([], generation)

    # Assert
    verify_current_mock.assert_not_called()


def test_transform_raises_on_generation_stale(
    valid_coins: tuple[list[RawCoinData], list[str]],
    mock_verify_current: VerifyCurrentSetup,
) -> None:
    # Arrange
    generation = 5
    raw_coins, _ = valid_coins

    verify_current_mock = mock_verify_current(
        AppError(
            f"This pipeline run is stale (generation {generation}); "
            "a newer run has replaced it."
        )
    )

    # Act
    with pytest.raises(AppError, match="stale"):
        transform.run(raw_coins, generation)

    # Assert
    verify_current_mock.assert_called_once_with(generation)


def test_transform_raises_when_rate_failure_is_reached(
    partially_valid_coins: tuple[list[RawCoinData], list[str]],
    mock_verify_current: VerifyCurrentSetup,
) -> None:
    # Arrange
    generation = 5
    raw_coins, _ = partially_valid_coins
    verify_current_mock = mock_verify_current()

    # Act
    with pytest.raises(AppError, match=r"50\.0% of rows invalid"):
        transform.run(raw_coins, generation)

    # Assert
    verify_current_mock.assert_called_with(generation)
