"""Базовые проверки для тестов платформы."""

from functools import cached_property

import pytest

from tests.assertions.core.collections import CollectionAssertions
from tests.assertions.core.models import ModelAssertions
from tests.assertions.core.primitives import PrimitiveAssertions
from tests.assertions.core.runner import StepRunner
from tests.config import VerificationSettings


class BaseAssertions:
    """Точка входа для проверок в тестах.

    Даёт доступ к группам проверок — примитивам, коллекциям и моделям — и к
    раннеру шагов, привязанному к подтестам pytest.
    """

    def __init__(
        self,
        subtests: pytest.Subtests,
        settings: VerificationSettings,
    ) -> None:
        """Связывает проверки с подтестами и настройками верификации.

        Args:
            subtests: Подтесты текущего теста.
            settings: Настройки верификации.
        """
        self._subtests = subtests
        self._runner = StepRunner(subtests)
        self._settings = settings

    @property
    def subtests(self) -> pytest.Subtests:
        """Подтесты текущего теста."""
        return self._subtests

    @property
    def settings(self) -> VerificationSettings:
        """Настройки верификации."""
        return self._settings

    @property
    def runner(self) -> StepRunner:
        """Раннер шагов проверок."""
        return self._runner

    @cached_property
    def primitives(self) -> PrimitiveAssertions:
        """Проверки примитивов: равенство, сравнение чисел, типы."""
        return PrimitiveAssertions(self._runner)

    @cached_property
    def collections(self) -> CollectionAssertions:
        """Проверки коллекций: подмножество, длина, предикаты."""
        return CollectionAssertions(self._runner)

    @cached_property
    def models(self) -> ModelAssertions:
        """Проверки моделей Pydantic с приложением диффа в Allure."""
        return ModelAssertions(self._runner)
