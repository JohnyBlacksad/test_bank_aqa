"""Ошибки аутентификации."""

from http import HTTPStatus

from tests.registries.errors.base import BankError


class AuthErrors(BankError):
    """Ошибки входа и проверки учётных данных."""

    INVALID_CREDENTIALS = ("Invalid credentials", HTTPStatus.UNAUTHORIZED)
    USERNAME_REQUIRED = ('The key "username" must be a non-empty string.', HTTPStatus.BAD_REQUEST)
    PASSWORD_REQUIRED = ('The key "password" must be a non-empty string.', HTTPStatus.BAD_REQUEST)
