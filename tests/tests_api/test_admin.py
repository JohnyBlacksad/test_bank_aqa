from collections.abc import Callable

import pytest

from api.application.admin_facade import AdminFacade
from api.domain.models.admin_schema import (
    CreateUserRequestSchema,
    CreateUserResponseSchema,
    GetUsersResponseSchema,
)
from api.domain.models.response_wrapper import ResponseWrapper
from tests.assertions.domain.admin_assertions import AdminAssertions
from tests.assertions.transport.response import ResponseAssertions


@pytest.mark.admin
class TestAdmin:
    @pytest.mark.asyncio
    async def test_create_user_successful(
        self,
        admin_facade: AdminFacade,
        user_payload: CreateUserRequestSchema,
        cleanup_users: list[int],
        admin_assertions: AdminAssertions,
    ) -> None:

        response = await admin_facade.create_user(request=user_payload)
        cleanup_users.append(response.id)

        admin_assertions.user_created(actual=response, expected_payload=user_payload)

    @pytest.mark.asyncio
    async def test_get_user_list_successful(
        self,
        admin_facade: AdminFacade,
        create_user_with_list: list[CreateUserResponseSchema],
        admin_assertions: AdminAssertions,
        response_assertions: Callable[
            [ResponseWrapper[list[GetUsersResponseSchema]]], ResponseAssertions[list[GetUsersResponseSchema]]
        ],
    ) -> None:
        raw_response = await admin_facade.get_users(strict=False)
        response_assertions(raw_response).is_succeeded()
        admin_assertions.users_list_contains(raw_response.unwrap(), create_user_with_list)

    @pytest.mark.asyncio
    async def test_delete_user_by_id(
        self,
        admin_facade: AdminFacade,
        user_payload: CreateUserRequestSchema,
        cleanup_users: list[int],
        admin_assertions: AdminAssertions,
    ) -> None:
        response = await admin_facade.create_user(request=user_payload)
        cleanup_users.append(response.id)

        deleted = await admin_facade.delete_user_by_id(user_id=response.id)
        admin_assertions.user_deleted(response=deleted)

    @pytest.mark.asyncio
    async def test_delete_all_users(
        self,
        admin_facade: AdminFacade,
        create_user_with_list: list[CreateUserResponseSchema],
        admin_assertions: AdminAssertions,
    ) -> None:

        deleted_all = await admin_facade.delete_all_users()
        admin_assertions.users_all_deleted(actual=deleted_all)
