"""Реестр ошибок банка с HTTP-кодами состояний."""

from enum import StrEnum
from http import HTTPStatus


class BankError(StrEnum):
    """Ошибка банка: текст сообщения и HTTP-код состояния.

    Значение элемента — сообщение, которое может вернуться в ответе; код
    состояния доступен через атрибут `status`.
    """

    status: HTTPStatus

    def __new__(cls, value: str, status: HTTPStatus) -> "BankError":
        """Создаёт ошибку из сообщения и кода состояния.

        Args:
            value: Текст сообщения об ошибке.
            status: Ожидаемый HTTP-код состояния.

        Returns:
            BankError: Экземпляр ошибки.
        """
        obj = str.__new__(cls, value)
        obj._value_ = value
        obj.status = status
        return obj
