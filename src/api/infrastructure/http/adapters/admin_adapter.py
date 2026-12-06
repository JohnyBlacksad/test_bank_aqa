from typing import ClassVar

from pydantic import TypeAdapter

from api.domain.models.admin_schema import (
    CreateUserRequestSchema,
    CreateUserResponseSchema,
    DeleteAllUserResponseSchema,
    DeleteUserByIdResponseSchema,
    GetUsersResponseSchema,
)
from api.domain.models.response_wrapper import ResponseWrapper
from api.infrastructure.http.base_client.http_base_client import HttpBaseClient
from api.infrastructure.http.enums.api_endpoints import AdminEndpoints


class HttpAdminAdapter:
    _CREATE_USER: ClassVar[TypeAdapter[CreateUserResponseSchema]] = TypeAdapter(CreateUserResponseSchema)
    _USER_LIST: ClassVar[TypeAdapter[list[GetUsersResponseSchema]]] = TypeAdapter(list[GetUsersResponseSchema])
    _DELETE_ALL_USER: ClassVar[TypeAdapter[DeleteAllUserResponseSchema]] = TypeAdapter(DeleteAllUserResponseSchema)
    _DELETE_USER_BY_ID: ClassVar[TypeAdapter[DeleteUserByIdResponseSchema]] = TypeAdapter(DeleteUserByIdResponseSchema)

    def __init__(self, http: HttpBaseClient):
        self._http = http

    async def create_user(
            self,
            request: CreateUserRequestSchema,
        ) -> ResponseWrapper[CreateUserResponseSchema]:
        return await self._http.post(
            AdminEndpoints.CREATE_USER,
            self._CREATE_USER,
            payload=request,
        )

    async def get_users(self) -> ResponseWrapper[list[GetUsersResponseSchema]]:
        return await self._http.get(
            AdminEndpoints.USERS,
            self._USER_LIST,
        )

    async def delete_all_users(self) -> ResponseWrapper[DeleteAllUserResponseSchema]:
        return await self._http.delete(
            AdminEndpoints.USERS,
            self._DELETE_ALL_USER,
        )

    async def delete_user_by_id(
            self,
            user_id: int
        ) -> ResponseWrapper[DeleteUserByIdResponseSchema]:
        return await self._http.delete(
            AdminEndpoints.DELETE_USER.format(user_id=user_id),
            self._DELETE_USER_BY_ID,
        )
