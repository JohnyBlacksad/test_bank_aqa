import asyncio
from collections.abc import AsyncIterable

import pytest
import pytest_asyncio
from dishka import AsyncContainer

from api.application.admin_facade import AdminFacade
from api.domain.models.admin_schema import CreateUserRequestSchema, CreateUserResponseSchema
from tests.utils.generators.user_generator import UserGenerator


@pytest_asyncio.fixture
async def admin_facade(
    dishka_request: AsyncContainer
    ) -> AdminFacade:
    facade: AdminFacade = await dishka_request.get(AdminFacade)
    await facade.authorize_admin()
    return facade


@pytest.fixture
def user_payload() -> CreateUserRequestSchema:
    return UserGenerator.generate_valid_user()


@pytest_asyncio.fixture
async def cleanup_users(
    admin_facade: AdminFacade,
    ) -> AsyncIterable[list[int]]:
    user_ids: list[int] = []

    try:
        yield user_ids
    finally:
        for uid in reversed(user_ids):
            await admin_facade.delete_user_by_id(user_id=uid, strict=False)

@pytest_asyncio.fixture
async def created_user_with_cleanup(
    admin_facade: AdminFacade,
) -> AsyncIterable[CreateUserResponseSchema]:
    payload = UserGenerator.generate_valid_user()
    user = await admin_facade.create_user(payload)
    try:
        yield user
    finally:
        await admin_facade.delete_user_by_id(user_id=user.id, strict=False)


@pytest.fixture
def payload_user_list(request: pytest.FixtureRequest) -> list[CreateUserRequestSchema]:
    count: int = getattr(request, "param", 5)
    return [UserGenerator.generate_valid_user() for _ in range(count)]


@pytest_asyncio.fixture
async def create_user_with_list(
    admin_facade: AdminFacade,
    payload_user_list: list[CreateUserRequestSchema],
    cleanup_users: list[int],
) -> list[CreateUserResponseSchema]:
    responses = await asyncio.gather(*(admin_facade.create_user(payload) for payload in payload_user_list))
    users = list(responses)
    cleanup_users.extend(user.id for user in users)
    return users
