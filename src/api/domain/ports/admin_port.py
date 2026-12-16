"""Порт администрирования пользователей."""

from typing import Protocol

from api.domain.models.admin_schema import (
    CreateUserRequestSchema,
    CreateUserResponseSchema,
    DeleteAllUserResponseSchema,
    DeleteUserByIdResponseSchema,
    GetUsersResponseSchema,
)
from api.domain.models.response_wrapper import ResponseWrapper


class AdminPort(Protocol):
    """Контракт операций управления пользователями.

    Реализации возвращают `ResponseWrapper`, а не готовые DTO:
    признак неуспеха ответа проверяется вызывающим кодом до вызова `unwrap()`.
    """

    async def create_user(
        self,
        request: CreateUserRequestSchema,
    ) -> ResponseWrapper[CreateUserResponseSchema]:
        """Создает пользователя с заданной ролью.

        Args:
            request: Данные нового пользователя (`CreateUserRequestSchema`).

        Returns:
            ResponseWrapper[CreateUserResponseSchema]: Обёртка с данными созданного
            пользователя в поле `data` при успехе (`is_success=True`), иначе `None`
            с описанием ошибки в `error_message`.
        """
        ...

    async def get_users(self) -> ResponseWrapper[list[GetUsersResponseSchema]]:
        """Возвращает список всех пользователей.

        Returns:
            ResponseWrapper[list[GetUsersResponseSchema]]: Обёртка со списком
            пользователей в поле `data` при успехе (`is_success=True`), иначе `None`
            с описанием ошибки в `error_message`.
        """
        ...

    async def delete_all_users(self) -> ResponseWrapper[DeleteAllUserResponseSchema]:
        """Удаляет всех пользователей.

        Returns:
            ResponseWrapper[DeleteAllUserResponseSchema]: Обёртка с числом удалённых
            пользователей (`deleted_count`) в поле `data` при успехе (`is_success=True`),
            иначе `None` с описанием ошибки в `error_message`.
        """
        ...

    async def delete_user_by_id(self, user_id: int) -> ResponseWrapper[DeleteUserByIdResponseSchema]:
        """Удаляет пользователя по его ID.

        Args:
            user_id: ID удаляемого пользователя.

        Returns:
            ResponseWrapper[DeleteUserByIdResponseSchema]: Обёртка с текстом подтверждения
            удаления в поле `data` при успехе (`is_success=True`), иначе `None` с описанием
            ошибки в `error_message`.
        """
        ...
