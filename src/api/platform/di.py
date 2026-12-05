from collections.abc import AsyncIterable

import httpx
from dishka import Provider, Scope, provide

from api.platform.config import ApiSettings


class ApiProvider(Provider):
    @provide(scope=Scope.APP)
    async def get_http_client(self, settings: ApiSettings) -> AsyncIterable[httpx.AsyncClient]:
        async with httpx.AsyncClient(
            base_url=settings.base_url,
            timeout=settings.timeout,
        ) as client:
            yield client
