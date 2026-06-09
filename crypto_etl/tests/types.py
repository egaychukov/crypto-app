from collections.abc import Callable
from typing import Any, TypeAlias

from pytest_mock import MockType

GeckoClientSetup: TypeAlias = Callable[[Any], tuple[MockType, MockType]]
VerifyCurrentSetup: TypeAlias = Callable[[Any], MockType]
