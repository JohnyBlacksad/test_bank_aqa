import pytest_asyncio
from dishka import AsyncContainer

from api.domain.ports.auth_port import AuthPort
from api.platform.config import ApiSettings


@pytest_asyncio.fixture
async def auth_port(dishka_request: AsyncContainer) -> AuthPort:
    port: AuthPort = await dishka_request.get(AuthPort)
    return port


@pytest_asyncio.fixture
async def api_settings(dishka_request: AsyncContainer) -> ApiSettings:
    settings: ApiSettings = await dishka_request.get(ApiSettings)
    return settings
