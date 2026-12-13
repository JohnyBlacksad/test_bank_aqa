from collections.abc import Callable
from typing import TypeVar

import pytest

from tests.registries.markers.base import BaseMarkerEnum

TestContainer = TypeVar("TestContainer", bound=type)


def marks(*markers: BaseMarkerEnum) -> Callable[[TestContainer], TestContainer]:
    def decorator(container: TestContainer) -> TestContainer:
        existing = tuple(getattr(container, "pytestmark", ()))
        container.pytestmark = [*existing, *(getattr(pytest.mark, marker.value) for marker in markers)]
        return container

    return decorator
