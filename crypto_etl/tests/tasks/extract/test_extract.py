import coingecko_sdk
import httpx
import pytest
from coingecko_sdk.types.coins.market_get_response import MarketGetResponseItem
from pytest_mock import MockerFixture

from app.core.config import settings
from app.core.errors import AppError
from app.tasks.extract import extract, to_raw_coin_data
from app.utils.backoff import get_backoff_countdown
from tests.types import GeckoClientSetup, VerifyCurrentSetup


GECKO_REQUEST = httpx.Request("GET", "https://api.coingecko.com")


def test_extract_gets_data_properly(
    gecko_response: list[MarketGetResponseItem],
    mock_gecko_client: GeckoClientSetup,
    mock_verify_current: VerifyCurrentSetup,
) -> None:
    # Arrange
    expected_coins = [to_raw_coin_data(gecko_coin) for gecko_coin in gecko_response]
    generation = 5

    verify_current_mock = mock_verify_current()
    gecko_mock, get_client_mock = mock_gecko_client(lambda: gecko_response)

    # Act
    actual_coins = extract.run(generation)

    # Assert
    assert actual_coins == expected_coins
    verify_current_mock.assert_called_with(generation)
    get_client_mock.assert_called_once()
    gecko_mock.get_top_market_cap_coins.assert_called_once()


def test_extract_raises_when_verify_current_fails(
    mock_gecko_client: GeckoClientSetup,
    mock_verify_current: VerifyCurrentSetup,
) -> None:
    # Arrange
    generation = 5
    verify_current_mock = mock_verify_current(
        AppError(
            f"This pipeline run is stale (generation {generation}); "
            "a newer run has replaced it."
        )
    )
    gecko_mock, get_client_mock = mock_gecko_client()

    # Act
    with pytest.raises(AppError, match="stale"):
        extract.run(generation)

    # Assert
    verify_current_mock.assert_called_once_with(generation)
    get_client_mock.assert_not_called()
    gecko_mock.get_top_market_cap_coins.assert_not_called()


@pytest.mark.parametrize(
    "gecko_error",
    [
        coingecko_sdk.APIConnectionError(request=GECKO_REQUEST),
        coingecko_sdk.InternalServerError(
            "Server error",
            response=httpx.Response(500, request=GECKO_REQUEST),
            body=None,
        ),
    ],
)
def test_extract_retries_with_backoff_on_api_availability_error(
    mocker: MockerFixture,
    mock_verify_current: VerifyCurrentSetup,
    mock_gecko_client: GeckoClientSetup,
    gecko_error: Exception,
) -> None:
    # Arrange
    generation = 5
    retry_attempt = 0

    mock_verify_current()
    mock_gecko_client(gecko_error)

    mocker.patch.object(extract.request, "retries", retry_attempt)
    retry_mock = mocker.patch.object(extract, "retry")

    expected_countdown = get_backoff_countdown(
        attempt=retry_attempt,
        base_seconds=settings.EXTRACT_CONNECTION_BACKOFF_BASE,
        max_seconds=settings.EXTRACT_CONNECTION_BACKOFF_MAX,
    )

    # Act
    extract.run(generation)

    # Assert
    retry_mock.assert_called_once()
    call_kwargs = retry_mock.call_args.kwargs
    assert call_kwargs["countdown"] == expected_countdown
    assert isinstance(call_kwargs["exc"], AppError)
    assert str(call_kwargs["exc"]) == "CoinGecko temporarily unavailable"


def test_extract_retries_on_rate_limit_error(
    mocker: MockerFixture,
    mock_verify_current: VerifyCurrentSetup,
    mock_gecko_client: GeckoClientSetup,
) -> None:
    # Arrange
    generation = 5

    mock_verify_current()
    mock_gecko_client(
        coingecko_sdk.RateLimitError(
            "Rate limited",
            response=httpx.Response(429, request=GECKO_REQUEST),
            body=None,
        )
    )

    retry_mock = mocker.patch.object(extract, "retry")

    # Act
    extract.run(generation)

    # Assert
    retry_mock.assert_called_once()
    call_kwargs = retry_mock.call_args.kwargs
    assert call_kwargs["countdown"] == settings.EXTRACT_RATELIMIT_RETRY_DELAY
    assert isinstance(call_kwargs["exc"], AppError)
    assert str(call_kwargs["exc"]) == "CoinGecko rate limited"


@pytest.mark.parametrize(
    ("error_cls", "status_code"),
    [
        (coingecko_sdk.AuthenticationError, 401),
        (coingecko_sdk.PermissionDeniedError, 403),
    ],
)
def test_extract_raises_app_error_on_access_denied_without_retry(
    mocker: MockerFixture,
    mock_verify_current: VerifyCurrentSetup,
    mock_gecko_client: GeckoClientSetup,
    error_cls: type[Exception],
    status_code: int,
) -> None:
    # Arrange
    generation = 5

    mock_verify_current()
    mock_gecko_client(
        error_cls(
            "Access denied",
            response=httpx.Response(status_code, request=GECKO_REQUEST),
            body=None,
        )
    )
    retry_mock = mocker.patch.object(extract, "retry")

    # Act
    with pytest.raises(AppError, match="access denied") as exc_info:
        extract.run(generation)

    # Assert
    assert isinstance(exc_info.value.__cause__, error_cls)
    retry_mock.assert_not_called()
