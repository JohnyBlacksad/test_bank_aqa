import asyncio
from collections.abc import AsyncIterable

import pytest
import pytest_asyncio
from dishka import AsyncContainer

from api.domain.models.admin_schema import CreateUserRequestSchema, CreateUserResponseSchema
from api.domain.models.auth_schema import AuthUserRequestSchema
from api.domain.ports.admin_port import AdminPort
from api.platform.config import ApiSettings
from api.platform.di import AdminAuth
from tests.utils.generators.user_generator import UserGenerator


@pytest_asyncio.fixture
async def admin_port(
        dishka_request: AsyncContainer,
        api_settings: ApiSettings
    ) -> AdminPort:
    admin_auth: AdminAuth = await dishka_request.get(AdminAuth)
    (await admin_auth.authorization(
        AuthUserRequestSchema(
            username=api_settings.backend_admin_username,
            password=api_settings.backend_admin_password.get_secret_value(),
        )
    )).unwrap()
    port: AdminPort = await dishka_request.get(AdminPort)
    return port

@pytest_asyncio.fixture
async def user_payload() -> CreateUserRequestSchema:
    return UserGenerator.generate_valid_user()


@pytest_asyncio.fixture
async def cleanup_users(
    admin_port: AdminPort,
    ) -> AsyncIterable[list[int]]:
    user_ids: list[int] = []

    try:
        yield user_ids
    finally:
        for uid in reversed(user_ids):
            await admin_port.delete_user_by_id(user_id=uid)

@pytest_asyncio.fixture
async def created_user_with_cleanup(
    admin_port: AdminPort,
) -> AsyncIterable[CreateUserResponseSchema]:
    payload = UserGenerator.generate_valid_user()
    user = (await admin_port.create_user(payload)).unwrap()
    try:
        yield user
    finally:
        await admin_port.delete_user_by_id(user_id=user.id)


@pytest.fixture
def payload_user_list(request: pytest.FixtureRequest) -> list[CreateUserRequestSchema]:
    count: int = getattr(request, "param", 5)
    return [UserGenerator.generate_valid_user() for _ in range(count)]


@pytest_asyncio.fixture
async def create_user_with_list(
    admin_port: AdminPort,
    payload_user_list: list[CreateUserRequestSchema],
    cleanup_users: list[int],
) -> list[CreateUserResponseSchema]:
    responses = await asyncio.gather(*(admin_port.create_user(payload) for payload in payload_user_list))
    users = [res.unwrap() for res in responses]
    cleanup_users.extend(user.id for user in users)
    return users
