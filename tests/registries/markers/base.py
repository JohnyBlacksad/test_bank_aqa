"""Базовый тип маркера теста."""

from enum import StrEnum


class BaseMarkerEnum(StrEnum):
    """Маркер теста с описанием для регистрации в pytest.

    Attributes:
        description: Описание маркера для вывода в `pytest --markers`.
    """

    __test__ = False

    description: str

    def __new__(cls, value: str, description: str) -> "BaseMarkerEnum":
        """Создаёт маркер из имени и описания.

        Args:
            value: Имя маркера.
            description: Описание маркера.

        Returns:
            BaseMarkerEnum: Экземпляр маркера.
        """
        obj = str.__new__(cls, value)
        obj._value_ = value
        obj.description = description
        return obj
