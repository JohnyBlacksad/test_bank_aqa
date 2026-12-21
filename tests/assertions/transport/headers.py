"""Проверки HTTP-заголовков."""

from typing import Self

import pytest
from pydantic import BaseModel

from api.domain.models.transport_meta import HeadersBag
from tests.assertions.base_assertions import BaseAssertions
from tests.config import VerificationSettings
from tests.registries.assertion_template import HeaderFailureTemplate


class HeadersAssertions(BaseAssertions):
    """Проверки набора заголовков ответа.

    Ключи сравниваются в нижнем регистре, а каждый метод возвращает тот же
    объект, чтобы проверки можно было цепочкой.
    """

    def __init__(
        self,
        subtests: pytest.Subtests,
        settings: VerificationSettings,
        headers: HeadersBag,
    ) -> None:
        """Инициализирует проверки и сохраняет заголовки.

        Args:
            subtests: Подтесты текущего теста.
            settings: Настройки верификации.
            headers: Заголовки ответа.
        """
        super().__init__(subtests, settings)
        self._headers = headers

    def has_key(self, key: str) -> Self:
        """Проверяет наличие заголовка.

        Args:
            key: Имя заголовка.

        Returns:
            Self: Тот же объект проверок для цепочки вызовов.
        """
        normalized_key = key.lower()
        msg = f"Заголовок {key!r} присутствует"

        with self.runner.step(msg):
            if normalized_key not in self._headers.items:
                self.runner.attach_actual(sorted(self._headers.items.keys()))
                self.runner.fail(
                    HeaderFailureTemplate.KEY_MISSING.format(
                        msg=msg, key=key, available_keys=sorted(self._headers.items.keys())
                    )
                )

        return self

    def not_has_key(self, key: str) -> Self:
        """Проверяет отсутствие заголовка.

        Args:
            key: Имя заголовка.

        Returns:
            Self: Тот же объект проверок для цепочки вызовов.
        """
        normalized_key = key.lower()
        msg = f"Заголовок {key!r} отсутствует"

        with self.runner.step(msg):
            if normalized_key in self._headers.items:
                self.runner.attach_actual(sorted(self._headers.items.keys()))
                self.runner.fail(
                    HeaderFailureTemplate.KEY_PRESENT.format(
                        msg=msg, key=key, actual=self._headers.items[normalized_key]
                    )
                )

        return self

    def has_value(self, key: str, expected_value: str) -> Self:
        """Проверяет точное значение заголовка.

        Args:
            key: Имя заголовка.
            expected_value: Ожидаемое значение.

        Returns:
            Self: Тот же объект проверок для цепочки вызовов.
        """
        normalized_key = key.lower()
        actual_value = self._headers.items.get(normalized_key)
        self.primitives.equals(
            msg=f"Заголовок {key!r} == {expected_value}",
            actual=actual_value,
            expected=expected_value,
        )

        return self

    def contains_value(
        self,
        key: str,
        expected_substring: str,
    ) -> Self:
        """Проверяет вхождение подстроки в значение заголовка.

        Args:
            key: Имя заголовка.
            expected_substring: Ожидаемая подстрока.

        Returns:
            Self: Тот же объект проверок для цепочки вызовов.
        """
        normalized_key = key.lower()
        actual_value = self._headers.items.get(normalized_key)
        self.primitives.is_not_none(
            msg=f"Заголовок {key!r} присутствует",
            actual=actual_value,
        )

        if actual_value is not None:
            self.primitives.contains_text(
                msg=f"Заголовок {key!r} содержит {expected_substring!r}",
                actual=actual_value,
                expected_substring=expected_substring,
            )

        return self

    def match_schema(
        self,
        expected: BaseModel,
        *,
        exclude: set[str] | None = None,
    ) -> Self:
        """Сравнивает заголовки с ожидаемой моделью.

        Модель валидируется из фактических заголовков тем же типом, что и
        ожидаемая, поэтому расхождение типов видно в диффе.

        Args:
            expected: Ожидаемая модель заголовков.
            exclude: Поля модели, исключаемые из сравнения.

        Returns:
            Self: Тот же объект проверок для цепочки вызовов.
        """
        actual_model = type(expected).model_validate(self._headers.items)
        self.models.match(
            msg="Заголовки совпадают с ожидаемой схемой",
            actual=actual_model,
            expected=expected,
            exclude=exclude,
        )

        return self
