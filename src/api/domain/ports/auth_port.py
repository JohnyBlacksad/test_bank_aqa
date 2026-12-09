from typing import Annotated, Protocol

from api.domain.models.auth_schema import AuthUserRequestSchema, AuthUserResponseSchema
from api.domain.models.response_wrapper import ResponseWrapper


class AuthPort(Protocol):
    async def authorization(
        self,
        request: AuthUserRequestSchema,
    ) -> ResponseWrapper[AuthUserResponseSchema]: ...


AdminAuth = Annotated[AuthPort, "admin"]
