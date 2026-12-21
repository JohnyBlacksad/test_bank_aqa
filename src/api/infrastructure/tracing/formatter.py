"""Форматирование и маскирование тел запросов и ответов."""

import json
from collections.abc import Mapping
from typing import ClassVar

type ScalarValue = str | int | float | bool | None
type PayloadValue = ScalarValue | list[PayloadValue] | Mapping[str, PayloadValue]
type QueryParams = Mapping[str, str | int | float | bool]

JSON_INDENT = 2
"""Отступ вложенных структур в отформатированном JSON для логов."""


class PayloadFormatter:
    """Форматирует тела для логов, маскируя чувствительные поля.

    Attributes:
        SENSITIVE_KEYS: Ключи, значения которых заменяются на `***`.
    """

    SENSITIVE_KEYS: ClassVar[frozenset[str]] = frozenset({"password", "token", "authorization", "secret"})

    def __init__(self, body_limit: int = 10000) -> None:
        """Сохраняет лимит длины тела.

        Args:
            body_limit: Максимальная длина текста в символах. По умолчанию `10000`.
        """
        self._body_limit = body_limit

    def mask(self, value: PayloadValue) -> PayloadValue:
        """Рекурсивно маскирует значения чувствительных ключей.

        Args:
            value: Значение для маскирования.

        Returns:
            Значение с заменёнными чувствительными полями.
        """
        if isinstance(value, Mapping):
            return {
                key: ("***" if key.lower() in self.SENSITIVE_KEYS else self.mask(item)) for key, item in value.items()
            }
        if isinstance(value, list):
            return [self.mask(item) for item in value]
        return value

    def dump(self, value: PayloadValue) -> str:
        """Сериализует значение в отформатированный JSON с маскированием.

        Структура выводится построчно с отступами, чтобы вложенные тела
        читались в логах как блоки, а не как одна длинная строка.

        Args:
            value: Значение для сериализации.

        Returns:
            Отформатированный JSON, либо `-`, если значение отсутствует.
        """
        if value is None:
            return "-"
        return json.dumps(self.mask(value), ensure_ascii=False, indent=JSON_INDENT)

    def truncate(self, text: str) -> str:
        """Обрезает текст до лимита длины.

        Args:
            text: Исходный текст.

        Returns:
            Текст в пределах лимита с пометкой о усечении.
        """
        if len(text) <= self._body_limit:
            return text
        return f"{text[: self._body_limit]}... (truncated, {len(text)} chars)"

    def format_body(self, text: str) -> str:
        """Форматирует тело ответа для лога.

        Пытается распарсить JSON и маскирует чувствительные поля; при неудаче
        обрезает исходный текст.

        Args:
            text: Тело ответа в виде строки.

        Returns:
            Отформатированное тело для логирования, либо `-` для пустого тела.
        """
        if not text.strip():
            return "-"
        try:
            parsed: PayloadValue = json.loads(text)
        except json.JSONDecodeError:
            return self.truncate(text)
        return self.truncate(self.dump(parsed))
