"""Проверки метаданных HTTP-ответа."""

from functools import cached_property
from http import HTTPStatus
from typing import Self

import pytest

from api.domain.models.transport_meta import HttpMetadata
from tests.assertions.base_assertions import BaseAssertions
from tests.assertions.transport.headers import HeadersAssertions
from tests.config import VerificationSettings


class HttpMetadataAssertions(BaseAssertions):
    """Проверки метаданных HTTP-ответа: кода состояния и заголовков."""

    def __init__(
        self,
        subtests: pytest.Subtests,
        settings: VerificationSettings,
        meta: HttpMetadata,
    ) -> None:
        """Инициализирует проверки и сохраняет метаданные.

        Args:
            subtests: Подтесты текущего теста.
            settings: Настройки верификации.
            meta: Метаданные HTTP-ответа.
        """
        super().__init__(subtests, settings)
        self._subtests = subtests
        self._meta = meta

    @cached_property
    def headers(self) -> HeadersAssertions:
        """Проверки заголовков ответа."""
        return HeadersAssertions(
            subtests=self._subtests,
            settings=self._settings,
            headers=self._meta.headers,
        )

    def has_status_code(self, expected_code: HTTPStatus) -> Self:
        """Проверяет код состояния ответа.

        Args:
            expected_code: Ожидаемый HTTP-код.

        Returns:
            Self: Тот же объект проверок для цепочки вызовов.
        """
        self.primitives.equals(
            msg=f"HTTP-статус == {expected_code.value}",
            actual=self._meta.status_code,
            expected=expected_code,
        )
        return self
