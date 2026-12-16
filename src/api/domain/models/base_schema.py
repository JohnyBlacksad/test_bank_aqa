"""Базовая схема DTO с общими правилами сериализации."""

from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, PlainSerializer
from pydantic.alias_generators import to_camel

JsonDecimal = Annotated[Decimal, PlainSerializer(float, return_type=float, when_used="json")]
"""Тип `Decimal`, который при сериализации в JSON преобразуется в `float`."""


class BaseSchema(BaseModel):
    """Базовая схема DTO для всех моделей запросов и ответов.

    Иммутабельна, запрещает лишние поля, генерирует camelCase-алиасы.

    Attributes:
        model_config: Словарь с конфигурацией схемы DTO.
    """

    model_config = ConfigDict(
        frozen=True,
        alias_generator=to_camel,
        populate_by_name=True,
        extra="forbid",
    )
