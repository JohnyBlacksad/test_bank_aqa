from collections.abc import AsyncIterable

import pytest_asyncio
from dishka import AsyncContainer

from di_container.container import build_container


@pytest_asyncio.fixture(scope="session")
async def dishka() -> AsyncIterable[AsyncContainer]:
    container = build_container()
    try:
        yield container
    finally:
        await container.close()

@pytest_asyncio.fixture(scope="function")
async def dishka_request(dishka: AsyncContainer) -> AsyncIterable[AsyncContainer]:
    async with dishka() as request_container:
        yield request_container
