"""Схемы DTO для администратирования пользователей."""

from api.domain.models.auth_schema import UserBaseSchema
from api.domain.models.base_schema import BaseSchema
from api.registries.user_role_dto import UserRole


class CreateUserRequestSchema(BaseSchema):
    """Схема DTO для запроса создания пользователя.

    Attributes:
        username: Имя нового пользователя.
        password: Пароль нового пользователя.
        role: Роль, назначаемая пользователю.
    """

    username: str
    password: str
    role: UserRole


class CreateUserResponseSchema(UserBaseSchema):
    """Схема DTO для ответа создания пользователя.

    Наследует `username` и `role` от `UserBaseSchema`.

    Attributes:
        id: ID созданного пользователя.
        password: Хэш пароля пользователя.
    """

    id: int
    password: str


class GetUsersResponseSchema(UserBaseSchema):
    """Схема DTO для элемента списка пользователей.

    Наследует `username` и `role` от `UserBaseSchema`.

    Attributes:
        id: ID пользователя.
    """

    id: int


class DeleteAllUserResponseSchema(BaseSchema):
    """Схема DTO для ответа удаления всех пользователей.

    Attributes:
        message: Текст подтверждения удаления.
        deleted_count: Количество удалённых пользователей.
    """

    message: str
    deleted_count: int


class DeleteUserByIdResponseSchema(BaseSchema):
    """Схема DTO для ответа удаления пользователя по ID.

    Attributes:
        message: Текст подтверждения удаления пользователя.
    """

    message: str
