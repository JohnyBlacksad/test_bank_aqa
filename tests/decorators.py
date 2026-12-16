"""Декораторы для тестов."""

from collections.abc import Callable
from typing import Any, TypeVar, cast

import pytest

from tests.registries.markers.base import BaseMarkerEnum

TestContainer = TypeVar("TestContainer", bound=type)


def marks(*markers: BaseMarkerEnum) -> Callable[[TestContainer], TestContainer]:
    """Добавляет маркеры к классу или функции теста.

    Уже существующие `pytestmark` сохраняются, новые дописываются в конец.

    Args:
        *markers: Маркеры из реестров маркеров.

    Returns:
        Callable[[TestContainer], TestContainer]: Декоратор для контейнера теста.
    """

    def decorator(container: TestContainer) -> TestContainer:
        existing = tuple(getattr(container, "pytestmark", ()))
        cast(Any, container).pytestmark = [*existing, *(getattr(pytest.mark, marker.value) for marker in markers)]
        return container

    return decorator
