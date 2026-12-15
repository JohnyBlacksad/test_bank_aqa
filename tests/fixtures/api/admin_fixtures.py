import asyncio
from collections.abc import AsyncIterable

import pytest
import pytest_asyncio
from dishka import AsyncContainer

from api.application.admin_facade import AdminFacade
from api.domain.models.admin_schema import CreateUserRequestSchema, CreateUserResponseSchema
from di_container.api_provider import ADMIN_COMPONENT
from tests.registries.errors.admin import AdminErrors
from tests.registries.limits import BankLimits
from tests.types import Violation
from tests.utils.cleanup import cleanup_user
from tests.utils.generators.user_generator import UserGenerator


@pytest_asyncio.fixture
async def admin_facade(dishka_request: AsyncContainer) -> AdminFacade:
    facade: AdminFacade = await dishka_request.get(AdminFacade, component=ADMIN_COMPONENT)
    await facade.authorize_admin()
    return facade


@pytest_asyncio.fixture
async def cleanup_users(
    admin_facade: AdminFacade,
) -> AsyncIterable[list[int]]:
    user_ids: list[int] = []

    try:
        yield user_ids
    finally:
        for uid in reversed(user_ids):
            await cleanup_user(admin_facade, uid)


@pytest.fixture
def user_payload() -> CreateUserRequestSchema:
    return UserGenerator.generate_valid_user()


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


@pytest.fixture
def username_violations() -> list[Violation[str]]:
    limits = BankLimits.USERNAME_LENGTH

    return [
        Violation(UserGenerator.generate_username_of_length(limits.min - 1), AdminErrors.USERNAME_MIN_LENGTH),
        Violation(UserGenerator.generate_username_of_length(limits.max + 1), AdminErrors.USERNAME_MAX_LENGTH),
        Violation(UserGenerator.generate_username_with_forbidden_char(), AdminErrors.USERNAME_INVALID_CHARS),
    ]


@pytest.fixture
def password_violations() -> list[Violation[str]]:
    min_length = BankLimits.PASSWORD_MIN_LENGTH

    return [
        Violation(UserGenerator.generate_password_of_length(min_length - 1), AdminErrors.PASSWORD_MIN_LENGTH),
        Violation(UserGenerator.generate_password_without_uppercase(), AdminErrors.PASSWORD_UPPERCASE),
        Violation(UserGenerator.generate_password_without_lowercase(), AdminErrors.PASSWORD_LOWERCASE),
        Violation(UserGenerator.generate_password_without_digits(), AdminErrors.PASSWORD_DIGIT),
        Violation(UserGenerator.generate_password_without_specials(), AdminErrors.PASSWORD_SPECIAL),
    ]
