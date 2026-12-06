from collections.abc import AsyncIterable

import pytest_asyncio
from dishka import AsyncContainer, make_async_container

from api.platform.di import ApiProvider
from di_container.di import RootProvider


@pytest_asyncio.fixture(scope="session")
async def dishka() -> AsyncIterable[AsyncContainer]:
    container = make_async_container(RootProvider(), ApiProvider())
    try:
        yield container
    finally:
        await container.close()

@pytest_asyncio.fixture(scope="function")
async def dishka_request(dishka: AsyncContainer) -> AsyncIterable[AsyncContainer]:
    async with dishka() as request_container:
        yield request_container
