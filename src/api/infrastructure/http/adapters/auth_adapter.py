"""HTTP-адаптер аутентификации пользователей."""

from typing import ClassVar

from pydantic import TypeAdapter

from api.domain.models.auth_schema import (
    AuthUserRequestSchema,
    AuthUserResponseSchema,
)
from api.domain.models.response_wrapper import ResponseWrapper
from api.infrastructure.http.base_client.http_base_client import HttpBaseClient
from api.registries.http_api_endpoints import AuthEndpoints


class HttpAuthAdapter:
    """HTTP-адаптер операции аутентификации.

    Реализует контракт `AuthPort` и сохраняет полученный токен в клиенте,
    чтобы последующие запросы уходили с заголовком `Authorization`.
    """

    _AUTH_ADAPTER: ClassVar[TypeAdapter[AuthUserResponseSchema]] = TypeAdapter(AuthUserResponseSchema)

    def __init__(self, http: HttpBaseClient) -> None:
        """Сохраняет клиент для выполнения запросов.

        Args:
            http: HTTP-клиент, выполняющий запросы.
        """
        self._http = http

    async def authorization(
        self,
        request: AuthUserRequestSchema,
    ) -> ResponseWrapper[AuthUserResponseSchema]:
        """Отправляет запрос на аутентификацию и сохраняет JWT.

        При успешном ответе токен передается в `HttpBaseClient.set_token`,
        поэтому все последующие запросы уходят с заголовком `Authorization`.

        Args:
            request: Логин и пароль пользователя (`AuthUserRequestSchema`).

        Returns:
            ResponseWrapper[AuthUserResponseSchema]: Обёртка ответа транспорта.
        """
        response = await self._http.post(
            AuthEndpoints.AUTH,
            self._AUTH_ADAPTER,
            payload=request,
        )

        if response.is_success and response.data is not None:
            self._http.set_token(response.data.token)

        return response
