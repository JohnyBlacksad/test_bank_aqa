"""Ошибки аутентификации."""

from http import HTTPStatus

from tests.registries.errors.base import BankError


class AuthErrors(BankError):
    """Ошибки входа и проверки учётных данных."""

    INVALID_CREDENTIALS = ("Invalid credentials", HTTPStatus.UNAUTHORIZED)
