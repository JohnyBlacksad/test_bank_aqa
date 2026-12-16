"""Порт аутентификации пользователей."""

from typing import Protocol

from api.domain.models.auth_schema import AuthUserRequestSchema, AuthUserResponseSchema
from api.domain.models.response_wrapper import ResponseWrapper


class AuthPort(Protocol):
    """Контракт операции аутентификации пользователя.

    Реализации возвращают `ResponseWrapper`, а не готовые DTO:
    признак неуспеха ответа проверяется вызывающим кодом до вызова `unwrap()`.
    """

    async def authorization(
        self,
        request: AuthUserRequestSchema,
    ) -> ResponseWrapper[AuthUserResponseSchema]:
        """Аутентифицирует пользователя и возвращает JWT.

        Args:
            request: Логин и пароль пользователя (`AuthUserRequestSchema`).

        Returns:
            ResponseWrapper[AuthUserResponseSchema]: Обёртка с JWT-токеном в поле `data`
            при успехе (`is_success=True`), иначе `None` с описанием ошибки в
            `error_message`.
        """
        ...
