from http import HTTPStatus

from tests.registries.errors.base import BankError


class AuthErrors(BankError):
    INVALID_CREDENTIALS = ("Invalid credentials", HTTPStatus.UNAUTHORIZED)
