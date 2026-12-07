import pytest_asyncio
from dishka import AsyncContainer

from api.application.user_facade import UserFacade
from api.domain.models.admin_schema import CreateUserResponseSchema
from api.domain.models.auth_schema import AuthUserRequestSchema
from api.domain.ports.auth_port import AuthPort
from api.platform.config import ApiSettings


@pytest_asyncio.fixture
async def api_settings(dishka_request: AsyncContainer) -> ApiSettings:
    settings: ApiSettings = await dishka_request.get(ApiSettings)
    return settings

@pytest_asyncio.fixture
async def user_facade(dishka_request: AsyncContainer) -> UserFacade:
    facade: UserFacade = await dishka_request.get(UserFacade)
    return facade

@pytest_asyncio.fixture
async def authorized_user(
    user_facade: UserFacade,
    created_user_with_cleanup: CreateUserResponseSchema,
    ) -> tuple[UserFacade, CreateUserResponseSchema]:

    await user_facade.authorization(
        AuthUserRequestSchema(
            username=created_user_with_cleanup.username,
            password=created_user_with_cleanup.password,
        )
    )

    return (user_facade, created_user_with_cleanup)