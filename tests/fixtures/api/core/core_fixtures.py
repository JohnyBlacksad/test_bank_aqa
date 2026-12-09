from collections.abc import AsyncIterable

import pytest
import pytest_asyncio
from dishka import AsyncContainer

from tests.assertions.manager import AssertManager
from tests.di_container.container import build_test_container


@pytest_asyncio.fixture(scope="session")
async def dishka() -> AsyncIterable[AsyncContainer]:
    container = build_test_container()
    try:
        yield container
    finally:
        await container.close()

@pytest_asyncio.fixture(scope="function")
async def dishka_request(
        dishka: AsyncContainer,
        subtests: pytest.Subtests
    ) -> AsyncIterable[AsyncContainer]:
    async with dishka(context={pytest.Subtests: subtests}) as request_container:
        yield request_container

@pytest_asyncio.fixture(scope="function")
async def assertions(dishka_request: AsyncContainer) -> AssertManager:
    return await dishka_request.get(AssertManager)
