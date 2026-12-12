from collections.abc import (
    AsyncIterable,
    Callable,
)
from typing import TypeVar

import pytest
import pytest_asyncio
from dishka import AsyncContainer

from api.domain.models.response_wrapper import ResponseWrapper
from tests.assertions.base_assertions import BaseAssertions
from tests.assertions.domain.account_assertions import AccountAssertions
from tests.assertions.domain.admin_assertions import AdminAssertions
from tests.assertions.domain.credit_assertions import CreditAssertions
from tests.assertions.domain.user_assertions import UserAssertions
from tests.assertions.transport.response import ResponseAssertions
from tests.config import VerificationSettings
from tests.di_container.container import build_test_container

PayloadT = TypeVar("PayloadT")


@pytest_asyncio.fixture(scope="session")
async def dishka() -> AsyncIterable[AsyncContainer]:
    container = build_test_container()
    try:
        yield container
    finally:
        await container.close()


@pytest_asyncio.fixture(scope="function")
async def dishka_request(dishka: AsyncContainer, subtests: pytest.Subtests) -> AsyncIterable[AsyncContainer]:
    async with dishka(context={pytest.Subtests: subtests}) as request_container:
        yield request_container


@pytest_asyncio.fixture(scope="function")
async def base_assertions(dishka_request: AsyncContainer) -> BaseAssertions:
    return await dishka_request.get(BaseAssertions)


@pytest_asyncio.fixture(scope="function")
async def response_assertions(
    dishka_request: AsyncContainer,
    subtests: pytest.Subtests,
) -> Callable[[ResponseWrapper[PayloadT]], ResponseAssertions[PayloadT]]:
    settings = await dishka_request.get(VerificationSettings)
    return lambda wrapper: ResponseAssertions(subtests, settings, wrapper)


@pytest_asyncio.fixture(scope="function")
async def admin_assertions(dishka_request: AsyncContainer) -> AdminAssertions:
    return await dishka_request.get(AdminAssertions)


@pytest_asyncio.fixture(scope="function")
async def user_assertions(dishka_request: AsyncContainer) -> UserAssertions:
    return await dishka_request.get(UserAssertions)


@pytest_asyncio.fixture(scope="function")
async def account_assertions(dishka_request: AsyncContainer) -> AccountAssertions:
    return await dishka_request.get(AccountAssertions)


@pytest_asyncio.fixture(scope="function")
async def credit_assertions(dishka_request: AsyncContainer) -> CreditAssertions:
    return await dishka_request.get(CreditAssertions)
