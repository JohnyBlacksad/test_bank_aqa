"""Фасад операций администратора для тестов."""

from typing import Literal, overload

import allure

from api.domain.models.admin_schema import (
    CreateUserRequestSchema,
    CreateUserResponseSchema,
    DeleteAllUserResponseSchema,
    DeleteUserByIdResponseSchema,
    GetUsersResponseSchema,
)
from api.domain.models.auth_schema import (
    AuthUserRequestSchema,
    AuthUserResponseSchema,
)
from api.domain.models.response_wrapper import ResponseWrapper
from api.domain.ports.admin_port import AdminPort
from api.domain.ports.auth_port import AuthPort
from api.platform.config import ApiSettings


class AdminFacade:
    """Прикладной слой администраторских операций.

    Скрывает порты за фасадом и оформляет каждое обращение как шаг Allure.
    """

    def __init__(
        self,
        admin_port: AdminPort,
        admin_auth: AuthPort,
        settings: ApiSettings,
    ) -> None:
        """Сохраняет порты и настройки API.

        Args:
            admin_port: Порт администраторских операций.
            admin_auth: Порт авторизации.
            settings: Настройки API, включая учётные данные администратора.
        """
        self._admin = admin_port
        self._auth = admin_auth
        self._settings = settings

    async def authorize_admin(self) -> AuthUserResponseSchema:
        """Авторизует администратора под учётной записью из настроек.

        Returns:
            AuthUserResponseSchema: Ответ авторизации администратора.
        """
        with allure.step(f"Авторизоваться под администратором: '{self._settings.backend_admin_username}'"):
            request = AuthUserRequestSchema(
                username=self._settings.backend_admin_username,
                password=self._settings.backend_admin_password.get_secret_value(),
            )
            return (await self._auth.authorization(request)).unwrap()

    @overload
    async def create_user(
        self,
        request: CreateUserRequestSchema,
        *,
        strict: Literal[True] = True,
    ) -> CreateUserResponseSchema: ...

    @overload
    async def create_user(
        self,
        request: CreateUserRequestSchema,
        *,
        strict: Literal[False],
    ) -> ResponseWrapper[CreateUserResponseSchema]: ...

    async def create_user(
        self, request: CreateUserRequestSchema, *, strict: bool = True
    ) -> CreateUserResponseSchema | ResponseWrapper[CreateUserResponseSchema]:
        """Создаёт пользователя через администраторский порт.

        Args:
            request: Данные нового пользователя.
            strict: Если `True`, вернуть полезную нагрузку; иначе обёртку `ResponseWrapper`.

        Returns:
            Созданный пользователь или обёртка ответа.
        """
        with allure.step(f"Создать пользователя '{request.username}':'{request.role}'"):
            response = await self._admin.create_user(request)
            return response.unwrap() if strict else response

    @overload
    async def get_users(self, *, strict: Literal[True] = True) -> list[GetUsersResponseSchema]: ...

    @overload
    async def get_users(
        self,
        *,
        strict: Literal[False],
    ) -> ResponseWrapper[list[GetUsersResponseSchema]]: ...

    async def get_users(
        self, *, strict: bool = True
    ) -> list[GetUsersResponseSchema] | ResponseWrapper[list[GetUsersResponseSchema]]:
        """Возвращает список всех пользователей.

        Args:
            strict: Если `True`, вернуть полезную нагрузку; иначе обёртку `ResponseWrapper`.

        Returns:
            Список пользователей или обёртка ответа.
        """
        with allure.step("Получить список всех пользователей"):
            response = await self._admin.get_users()
            return response.unwrap() if strict else response

    @overload
    async def delete_all_users(
        self,
        *,
        strict: Literal[True] = True,
    ) -> DeleteAllUserResponseSchema: ...

    @overload
    async def delete_all_users(
        self,
        *,
        strict: Literal[False],
    ) -> ResponseWrapper[DeleteAllUserResponseSchema]: ...

    async def delete_all_users(
        self,
        *,
        strict: bool = True,
    ) -> DeleteAllUserResponseSchema | ResponseWrapper[DeleteAllUserResponseSchema]:
        """Удаляет всех пользователей.

        Args:
            strict: Если `True`, вернуть полезную нагрузку; иначе обёртку `ResponseWrapper`.

        Returns:
            Результат удаления или обёртка ответа.
        """
        with allure.step("Запрос на удаление всех пользователей"):
            response = await self._admin.delete_all_users()
            return response.unwrap() if strict else response

    @overload
    async def delete_user_by_id(
        self,
        user_id: int,
        *,
        strict: Literal[True] = True,
    ) -> DeleteUserByIdResponseSchema: ...

    @overload
    async def delete_user_by_id(
        self,
        user_id: int,
        *,
        strict: Literal[False],
    ) -> ResponseWrapper[DeleteUserByIdResponseSchema]: ...

    async def delete_user_by_id(
        self,
        user_id: int,
        *,
        strict: bool = True,
    ) -> DeleteUserByIdResponseSchema | ResponseWrapper[DeleteUserByIdResponseSchema]:
        """Удаляет пользователя по идентификатору.

        Args:
            user_id: Идентификатор удаляемого пользователя.
            strict: Если `True`, вернуть полезную нагрузку; иначе обёртку `ResponseWrapper`.

        Returns:
            Результат удаления или обёртка ответа.
        """
        with allure.step(f"Запрос на удаление пользователя с ID = {user_id}"):
            response = await self._admin.delete_user_by_id(user_id)
            return response.unwrap() if strict else response
