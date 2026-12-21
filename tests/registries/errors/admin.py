"""Ошибки администраторских операций."""

from http import HTTPStatus

from tests.registries.errors.base import BankError


class AdminErrors(BankError):
    """Ошибки администраторских операций.

    Ошибки валидации имени пользователя и пароля возвращаются с кодом
    `400 BAD_REQUEST`; нарушение контроля доступа — с кодом, который
    фактически возвращает бэкенд (см. таблицу расхождений в README).
    """

    ADMIN_ACCESS_REQUIRED = ("Forbidden: Admin access required", HTTPStatus.UNAUTHORIZED)

    USERNAME_BLANK = ("Username cannot be blank", HTTPStatus.BAD_REQUEST)
    USERNAME_MIN_LENGTH = ("Username must be at least 3 characters long", HTTPStatus.BAD_REQUEST)
    USERNAME_MAX_LENGTH = ("Username cannot be longer than 15 characters", HTTPStatus.BAD_REQUEST)
    USERNAME_INVALID_CHARS = ("Username can only contain Latin letters and numbers", HTTPStatus.BAD_REQUEST)
    PASSWORD_BLANK = ("Password cannot be blank", HTTPStatus.BAD_REQUEST)
    PASSWORD_MIN_LENGTH = ("Password must be at least 8 characters long", HTTPStatus.BAD_REQUEST)
    PASSWORD_INVALID_CHARS = (
        "Password can only contain Latin letters, numbers and special characters",
        HTTPStatus.BAD_REQUEST,
    )
    PASSWORD_UPPERCASE = ("Password must contain at least one uppercase letter", HTTPStatus.BAD_REQUEST)
    PASSWORD_LOWERCASE = ("Password must contain at least one lowercase letter", HTTPStatus.BAD_REQUEST)
    PASSWORD_DIGIT = ("Password must contain at least one number", HTTPStatus.BAD_REQUEST)
    PASSWORD_SPECIAL = ("Password must contain at least one special character", HTTPStatus.BAD_REQUEST)
