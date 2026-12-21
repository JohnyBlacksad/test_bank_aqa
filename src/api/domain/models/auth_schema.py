"""Схемы DTO для аутентификации."""

from api.domain.models.base_schema import BaseSchema
from api.registries.user_role_dto import UserRole


class UserBaseSchema(BaseSchema):
    """Базовая схема DTO пользователя.

    Attributes:
        username: Имя пользователя.
        role: Роль, назначенная пользователю.
    """

    username: str
    role: UserRole


class AuthUserRequestSchema(BaseSchema):
    """Схема DTO для запроса авторизации пользователя.

    Attributes:
        username: Имя пользователя.
        password: Пароль пользователя.
    """

    username: str
    password: str


class AuthUserResponseSchema(BaseSchema):
    """Схема DTO для ответа на авторизацию пользователя.

    Attributes:
        token: JWT токен авторизации.
        user: Объект пользователя `UserBaseSchema`.
    """

    token: str
    user: UserBaseSchema
