from collections.abc import AsyncIterable

import httpx
from dishka import Provider, Scope, provide

from api.domain.ports.admin_port import AdminPort
from api.domain.ports.auth_port import AuthPort
from api.infrastructure.http.adapters.accounts_adapter import HttpAccountsAdapter
from api.infrastructure.http.adapters.admin_adapter import HttpAdminAdapter
from api.infrastructure.http.adapters.auth_adapter import HttpAuthAdapter
from api.infrastructure.http.adapters.credit_adapter import HttpCreditAdapter
from api.infrastructure.http.base_client.http_base_client import HttpBaseClient
from api.platform.config import ApiSettings


class ApiProvider(Provider):
    @provide(scope=Scope.APP)
    async def get_http_client(self, settings: ApiSettings) -> AsyncIterable[httpx.AsyncClient]:
        async with httpx.AsyncClient(
            base_url=settings.base_url,
            timeout=settings.timeout,
        ) as client:
            yield client

    base_client = provide(HttpBaseClient, scope=Scope.REQUEST)
    auth_port = provide(HttpAuthAdapter, scope=Scope.REQUEST, provides=AuthPort)
    admin_port = provide(HttpAdminAdapter, scope=Scope.REQUEST, provides=AdminPort)
    accounts_port = provide(HttpAccountsAdapter, scope=Scope.REQUEST, provides=HttpAccountsAdapter)
    credit_port = provide(HttpCreditAdapter, scope=Scope.REQUEST, provides=HttpCreditAdapter)
