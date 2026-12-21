"""Раннер шагов проверок."""

import logging
from collections.abc import Generator, Mapping
from contextlib import contextmanager
from typing import NoReturn

import allure
import pytest

from api.infrastructure.tracing.tracer import TRACE_ROOT_LOGGER
from tests.assertions.core import attachments
from tests.assertions.core.attachments import FieldDiff
from tests.errors.verification_error import VerificationError


class StepRunner:
    """Выполняет проверки как шаги pytest-подтеста и Allure.

    Каждый шаг открывается контекстом `subtests.test` вместе с `allure.step`,
    так что падение одной проверки не обрывает остальные.
    """

    def __init__(self, subtests: pytest.Subtests):
        """Сохраняет подтесты для открытия шагов.

        Args:
            subtests: Подтесты текущего теста.
        """
        self._subtests = subtests

    @contextmanager
    def step(self, msg: str) -> Generator[None]:
        """Открывает шаг проверки в подтестах и Allure.

        Args:
            msg: Название шага.

        Yields:
            None: Управление возвращается телу проверки.
        """
        with self._subtests.test(msg=msg), allure.step(msg):
            yield

    def attach_comparison(
        self,
        expected: object,
        actual: object,
        *,
        diff: Mapping[str, FieldDiff] | None = None,
    ) -> None:
        """Прикладывает к отчёту Allure ожидаемые и фактические данные проверки.

        Args:
            expected: Ожидаемые данные.
            actual: Фактические данные.
            diff: Готовый дифф; по умолчанию строится из `expected` и `actual`.
        """
        attachments.attach_comparison(expected, actual, diff=diff)

    def attach_actual(self, actual: object) -> None:
        """Прикладывает к отчёту Allure фактические данные проверки.

        Args:
            actual: Фактические данные.
        """
        attachments.attach_actual(actual)

    def fail(self, msg: str) -> NoReturn:
        """Логирует ошибку проверки и поднимает `VerificationError`.

        Args:
            msg: Текст ошибки проверки.

        Raises:
            VerificationError: Всегда, с операцией `ASSERTION STEP`.
        """
        logging.getLogger(f"{TRACE_ROOT_LOGGER}.check").warning(msg)
        raise VerificationError(msg, operation="ASSERTION STEP")
