"""Фикстуры админ-операций: фасад, пользователи и нарушения валидации."""

import asyncio
from collections.abc import AsyncIterable

import pytest
import pytest_asyncio
from dishka import AsyncContainer

from api.application.admin_facade import AdminFacade
from api.domain.models.admin_schema import CreateUserRequestSchema, CreateUserResponseSchema
from api.domain.models.auth_schema import AuthUserRequestSchema
from api.domain.ports.auth_port import AuthPort
from di_container.api_provider import ADMIN_COMPONENT
from tests.registries.errors.admin import AdminErrors
from tests.registries.limits import BankLimits
from tests.types import Violation
from tests.utils.cleanup import cleanup_user
from tests.utils.generators.user_generator import UserGenerator


@pytest_asyncio.fixture
async def admin_facade(dishka_request: AsyncContainer) -> AdminFacade:
    """Админ-фасад с выполненным входом администратора.

    Авторизация выполняется внутри фикстуры, поэтому тесты сразу получают
    доступ к админ-эндпоинтам.
    """
    facade: AdminFacade = await dishka_request.get(AdminFacade, component=ADMIN_COMPONENT)
    await facade.authorize_admin()
    return facade


@pytest_asyncio.fixture
async def cleanup_users(
    admin_facade: AdminFacade,
) -> AsyncIterable[list[int]]:
    """Список идентификаторов пользователей для очистки после теста.

    Тест добавляет в список созданные `user.id`; в конце каждый удаляется в
    обратном порядке. Ошибка удаления отдельного пользователя не скрывает
    остальные.
    """
    user_ids: list[int] = []

    try:
        yield user_ids
    finally:
        for uid in reversed(user_ids):
            await cleanup_user(admin_facade, uid)


@pytest.fixture
def user_payload() -> CreateUserRequestSchema:
    """Корректный запрос на создание пользователя."""
    return UserGenerator.generate_valid_user()


@pytest.fixture
def payload_user_list(request: pytest.FixtureRequest) -> list[CreateUserRequestSchema]:
    """Список корректных запросов на создание пользователей.

    Количество берётся из параметра теста (`request.param`), по умолчанию 5 —
    так фикстура переиспользуется в параметризованных тестах.
    """
    count: int = getattr(request, "param", 5)
    return [UserGenerator.generate_valid_user() for _ in range(count)]


@pytest_asyncio.fixture
async def create_user_with_list(
    admin_facade: AdminFacade,
    payload_user_list: list[CreateUserRequestSchema],
    cleanup_users: list[int],
) -> list[CreateUserResponseSchema]:
    """Создаёт список пользователей параллельно и регистрирует их для очистки.

    Все запросы уходят через `asyncio.gather`, поэтому порядок ответов не
    гарантирован; идентификаторы добавляются в `cleanup_users`.
    """
    responses = await asyncio.gather(*(admin_facade.create_user(payload) for payload in payload_user_list))
    users = list(responses)
    cleanup_users.extend(user.id for user in users)
    return users


@pytest_asyncio.fixture
async def admin_facade_as_user(
    dishka_request: AsyncContainer,
    admin_facade: AdminFacade,
    user_payload: CreateUserRequestSchema,
    cleanup_users: list[int],
) -> AsyncIterable[tuple[AdminFacade, CreateUserResponseSchema]]:
    """Админ-фасад, авторизованный обычным пользователем.

    Токен администратора заменяется кредами созданного пользователя, чтобы
    проверить контроль доступа к админ-эндпоинтам. Авторизация администратора
    восстанавливается до очистки пользователей, иначе удаление не пройдёт.
    """
    user = await admin_facade.create_user(request=user_payload)
    cleanup_users.append(user.id)

    auth_port: AuthPort = await dishka_request.get(AuthPort, component=ADMIN_COMPONENT)
    await auth_port.authorization(
        AuthUserRequestSchema(
            username=user_payload.username,
            password=user_payload.password,
        ),
    )

    try:
        yield (admin_facade, user)
    finally:
        await admin_facade.authorize_admin()


@pytest.fixture
def username_violations() -> list[Violation[str]]:
    """Некорректные имена пользователя с ожидаемыми ошибками.

    Слишком короткие и длинные имена, а также имя с недопустимым символом.
    """
    limits = BankLimits.USERNAME_LENGTH

    return [
        Violation(UserGenerator.generate_username_of_length(limits.min - 1), AdminErrors.USERNAME_MIN_LENGTH),
        Violation(UserGenerator.generate_username_of_length(limits.max + 1), AdminErrors.USERNAME_MAX_LENGTH),
        Violation(UserGenerator.generate_username_with_forbidden_char(), AdminErrors.USERNAME_INVALID_CHARS),
        Violation(UserGenerator.generate_username_with_russian_chars(), AdminErrors.USERNAME_INVALID_CHARS),
        Violation(UserGenerator.generate_blank_username(), AdminErrors.USERNAME_BLANK),
        Violation(UserGenerator.generate_whitespace_username(), AdminErrors.USERNAME_INVALID_CHARS),
    ]


@pytest.fixture
def password_violations() -> list[Violation[str]]:
    """Некорректные пароли: короткий и нарушающий каждое правило сложности."""
    min_length = BankLimits.PASSWORD_MIN_LENGTH

    return [
        Violation(UserGenerator.generate_password_of_length(min_length - 1), AdminErrors.PASSWORD_MIN_LENGTH),
        Violation(UserGenerator.generate_password_without_uppercase(), AdminErrors.PASSWORD_UPPERCASE),
        Violation(UserGenerator.generate_password_without_lowercase(), AdminErrors.PASSWORD_LOWERCASE),
        Violation(UserGenerator.generate_password_without_digits(), AdminErrors.PASSWORD_DIGIT),
        Violation(UserGenerator.generate_password_without_specials(), AdminErrors.PASSWORD_SPECIAL),
        Violation(UserGenerator.generate_password_with_russian_chars(), AdminErrors.PASSWORD_INVALID_CHARS),
        Violation(UserGenerator.generate_blank_password(), AdminErrors.PASSWORD_BLANK),
    ]
