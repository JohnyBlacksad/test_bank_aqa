"""Проверки обёрток ответа транспорта."""

from typing import Self

import pytest

from api.domain.models.response_wrapper import ResponseWrapper
from api.domain.models.transport_meta import HttpMetadata
from tests.assertions.base_assertions import BaseAssertions
from tests.assertions.transport.http_meta import HttpMetadataAssertions
from tests.config import VerificationSettings
from tests.registries.errors.base import BankError


class ResponseAssertions[PayloadT](BaseAssertions):
    """Проверки обёртки ответа `ResponseWrapper`.

    Каждый метод возвращает тот же объект, чтобы проверки можно было цепочкой,
    а метаданные доступны через `as_http()`.
    """

    def __init__(
        self,
        subtests: pytest.Subtests,
        settings: VerificationSettings,
        wrapper: ResponseWrapper[PayloadT],
    ) -> None:
        """Инициализирует проверки и сохраняет обёртку ответа.

        Args:
            subtests: Подтесты текущего теста.
            settings: Настройки верификации.
            wrapper: Обёртка ответа транспорта.
        """
        super().__init__(subtests, settings)
        self._subtests = subtests
        self._wrapper = wrapper

    def is_succeeded(self) -> Self:
        """Проверяет успешный ответ: `is_success` и наличие данных.

        Returns:
            Self: Тот же объект проверок для цепочки вызовов.
        """
        self.primitives.is_true(
            msg="Ответ: is_success == True",
            condition=self._wrapper.is_success,
        )
        self.primitives.is_not_none(msg="Данные ответа присутствуют", actual=self._wrapper.data)

        return self

    def is_failed(self) -> Self:
        """Проверяет неуспешный ответ: `is_success` ложно и данных нет.

        Returns:
            Self: Тот же объект проверок для цепочки вызовов.
        """
        self.primitives.is_false(
            msg="Ответ: is_success == False",
            condition=self._wrapper.is_success,
        )
        self.primitives.is_none(
            msg="Данные ответа отсутствуют",
            actual=self._wrapper.data,
        )
        return self

    def has_error_message(self, expected_substring: str) -> Self:
        """Проверяет подстроку в сообщении об ошибке.

        Args:
            expected_substring: Ожидаемая подстрока сообщения.

        Returns:
            Self: Тот же объект проверок для цепочки вызовов.
        """
        self.primitives.is_not_none(
            msg="Сообщение об ошибке присутствует",
            actual=self._wrapper.error_message,
        )
        if self._wrapper.error_message is not None:
            self.primitives.contains_text(
                msg=f"Сообщение об ошибке содержит {expected_substring!r}",
                actual=self._wrapper.error_message,
                expected_substring=expected_substring,
            )

        return self

    def has_error(self, error: BankError, *, message: str | None = None) -> Self:
        """Проверяет ответ на конкретную ошибку.

        Проверяет неуспешность, сообщение об ошибке и код состояния из ошибки.
        Если сообщение не задано, для поиска подстроки используется текст ошибки.

        Args:
            error: Ожидаемая ошибка с кодом состояния.
            message: Ожидаемое сообщение; по умолчанию берётся текст `error`.

        Returns:
            Self: Тот же объект проверок для цепочки вызовов.
        """
        self.is_failed()
        self.has_error_message(message if message is not None else error)
        self.as_http().has_status_code(error.status)

        return self

    def as_http(self) -> HttpMetadataAssertions:
        """Возвращает проверки HTTP-метаданных обёртки.

        Returns:
            HttpMetadataAssertions: Проверки кода состояния и заголовков.

        Raises:
            VerificationError: Если метаданные не являются `HttpMetadata`.
        """
        self.primitives.is_instance(
            msg="Метаданные транспорта — HttpMetadata",
            actual=self._wrapper.metadata,
            expected_type=HttpMetadata,
        )
        if not isinstance(self._wrapper.metadata, HttpMetadata):
            self.runner.attach_actual(type(self._wrapper.metadata).__name__)
            self.runner.fail(f"Ожидался HttpMetadata, получен {type(self._wrapper.metadata).__name__}")

        return HttpMetadataAssertions(
            subtests=self._subtests,
            settings=self._settings,
            meta=self._wrapper.metadata,
        )
