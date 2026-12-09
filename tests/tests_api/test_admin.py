import pytest

from api.application.admin_facade import AdminFacade
from api.domain.models.admin_schema import (
    CreateUserRequestSchema,
    CreateUserResponseSchema,
)
from tests.assertions.manager import AssertManager


class TestAdmin:

    @pytest.mark.asyncio
    async def test_create_user_successful(
        self,
        admin_facade: AdminFacade,
        user_payload: CreateUserRequestSchema,
        cleanup_users: list[int],
        assertions: AssertManager,
    ) -> None:

        response = await admin_facade.create_user(request=user_payload)
        cleanup_users.append(response.id)

        (
            assertions.user(response)
            .has_valid_id()
            .matches_payload(user_payload)
            .has_hashed_password(user_payload.password)
        )

    @pytest.mark.asyncio
    async def test_get_user_list_successful(
        self,
        admin_facade: AdminFacade,
        create_user_with_list: list[CreateUserResponseSchema],
        assertions: AssertManager,
        ) -> None:

        raw_response = await admin_facade.get_users(strict=False)

        assertions.response(raw_response).is_succeeded()
        assertions.user_list(raw_response.unwrap()).contains_users(create_user_with_list)
