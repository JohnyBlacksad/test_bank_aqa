from enum import StrEnum
from http import HTTPStatus


class BankError(StrEnum):
    status: HTTPStatus

    def __new__(cls, value: str, status: HTTPStatus) -> "BankError":
        obj = str.__new__(cls, value)
        obj._value_ = value
        obj.status = status
        return obj
