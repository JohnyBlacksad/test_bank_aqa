from typing import ClassVar

from pydantic import TypeAdapter

from api.domain.models.auth_schema import (
    AuthUserRequestSchema,
    AuthUserResponseSchema,
)
from api.domain.models.response_wrapper import ResponseWrapper
from api.infrastructure.http.base_client.http_base_client import HttpBaseClient
from api.infrastructure.http.enums.api_endpoints import AuthEndpoints


class HttpAuthAdapter:
    _AUTH_ADAPTER: ClassVar[TypeAdapter[AuthUserResponseSchema]] = TypeAdapter(AuthUserResponseSchema)

    def __init__(self, http: HttpBaseClient) -> None:
        self._http = http

    async def authorization(
            self,
            request: AuthUserRequestSchema,
        ) -> ResponseWrapper[AuthUserResponseSchema]:

        response = await self._http.post(
            AuthEndpoints.AUTH,
            self._AUTH_ADAPTER,
            payload=request,
        )

        if response.is_success and response.data is not None:
            self._http.set_token(response.data.token)

        return response
