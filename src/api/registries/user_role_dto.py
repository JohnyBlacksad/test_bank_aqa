"""Реестр ролей пользователей API."""

from enum import StrEnum


class UserRole(StrEnum):
    """Роли, назначаемые пользователю при создании."""

    ADMIN = "ROLE_ADMIN"
    USER = "ROLE_USER"
    CREDIT_USER = "ROLE_CREDIT_SECRET"
