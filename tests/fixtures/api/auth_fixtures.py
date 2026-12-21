"""Фикстуры аутентификации и подготовки пользователей."""

from collections.abc import AsyncIterable

import pytest
import pytest_asyncio
from dishka import AsyncContainer

from api.application.admin_facade import AdminFacade
from api.application.user_facade import UserFacade
from api.domain.models.admin_schema import CreateUserRequestSchema, CreateUserResponseSchema
from api.domain.models.auth_schema import AuthUserRequestSchema
from api.platform.config import ApiSettings
from di_container.api_provider import USER_COMPONENT
from tests.utils.cleanup import cleanup_user
from tests.utils.generators.user_generator import UserGenerator


@pytest_asyncio.fixture
async def api_settings(dishka_request: AsyncContainer) -> ApiSettings:
    """Настройки API из контейнера запроса."""
    return await dishka_request.get(ApiSettings)


@pytest_asyncio.fixture
async def user_facade(dishka_request: AsyncContainer) -> UserFacade:
    """Фасад пользовательских операций без авторизации."""
    return await dishka_request.get(UserFacade, component=USER_COMPONENT)


@pytest_asyncio.fixture
async def authorized_user(
    user_facade: UserFacade,
    user_payload: CreateUserRequestSchema,
    admin_facade: AdminFacade,
) -> AsyncIterable[tuple[UserFacade, CreateUserResponseSchema]]:
    """Созданный, авторизованный пользователь и его фасад.

    Пользователь создаётся через админ-фасад, затем выполняется вход; после теста
    пользователь удаляется.
    """
    user = await admin_facade.create_user(request=user_payload)

    try:
        await user_facade.authorization(
            AuthUserRequestSchema(
                username=user_payload.username,
                password=user_payload.password,
            )
        )

        yield (user_facade, user)
    finally:
        await cleanup_user(admin_facade, user.id)


@pytest_asyncio.fixture
async def registered_user(
    user_payload: CreateUserRequestSchema,
    admin_facade: AdminFacade,
) -> AsyncIterable[CreateUserResponseSchema]:
    """Созданный пользователь без авторизации.

    Подходит для проверок, которым нужен только факт регистрации; удаление
    выполняется после теста.
    """
    user = await admin_facade.create_user(request=user_payload)

    try:
        yield user
    finally:
        await cleanup_user(admin_facade, user.id)


@pytest.fixture
def wrong_password() -> str:
    """Валидный по формату пароль, который не принадлежит пользователю."""
    return UserGenerator.generate_valid_password()
