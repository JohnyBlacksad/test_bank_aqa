from typing import Protocol

from api.domain.models.admin_schema import (
    CreateUserRequestSchema,
    CreateUserResponseSchema,
    DeleteAllUserResponseSchema,
    DeleteUserByIdResponseSchema,
)
from api.domain.models.auth_schema import UserSchema
from api.domain.models.response_wrapper import ResponseWrapper


class AdminPort(Protocol):
    async def create_user(
            self,
            request: CreateUserRequestSchema,
        ) -> ResponseWrapper[CreateUserResponseSchema]: ...

    async def get_users(self) -> ResponseWrapper[list[UserSchema]]: ...

    async def delete_all_users(self) -> ResponseWrapper[DeleteAllUserResponseSchema]: ...

    async def delete_user_by_id(self, user_id: int) -> ResponseWrapper[DeleteUserByIdResponseSchema]: ...
