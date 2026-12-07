from collections.abc import AsyncIterable
from typing import Annotated

import httpx
from dishka import Provider, Scope, provide

from api.domain.ports.accounts_port import AccountsPort
from api.domain.ports.admin_port import AdminPort
from api.domain.ports.auth_port import AuthPort
from api.domain.ports.credit_port import CreditPort
from api.infrastructure.http.adapters.accounts_adapter import HttpAccountsAdapter
from api.infrastructure.http.adapters.admin_adapter import HttpAdminAdapter
from api.infrastructure.http.adapters.auth_adapter import HttpAuthAdapter
from api.infrastructure.http.adapters.credit_adapter import HttpCreditAdapter
from api.infrastructure.http.base_client.http_base_client import HttpBaseClient
from api.application.admin_facade import AdminFacade
from api.application.user_facade import UserFacade
from api.platform.config import ApiSettings

AdminClient = Annotated[HttpBaseClient, "admin"]
AdminAuth = Annotated[AuthPort, "admin"]


class ApiProvider(Provider):
    @provide(scope=Scope.REQUEST)
    async def get_http_client(self, settings: ApiSettings) -> AsyncIterable[httpx.AsyncClient]:
        async with httpx.AsyncClient(
            base_url=settings.base_url,
            timeout=settings.timeout,
        ) as client:
            yield client

    base_client = provide(HttpBaseClient, scope=Scope.REQUEST)
    auth_port = provide(HttpAuthAdapter, scope=Scope.REQUEST, provides=AuthPort)
    admin_port = provide(HttpAdminAdapter, scope=Scope.REQUEST, provides=AdminPort)
    accounts_port = provide(HttpAccountsAdapter, scope=Scope.REQUEST, provides=AccountsPort)
    credit_port = provide(HttpCreditAdapter, scope=Scope.REQUEST, provides=CreditPort)
    admin_facade = provide(AdminFacade, scope=Scope.REQUEST)
    user_facade = provide(UserFacade, scope=Scope.REQUEST)

    @provide(scope=Scope.REQUEST)
    def get_admin_client(self, client: httpx.AsyncClient) -> AdminClient:
        return HttpBaseClient(client)

    @provide(scope=Scope.REQUEST)
    def get_admin_auth(self, admin_client: AdminClient) -> AdminAuth:
        return HttpAuthAdapter(admin_client)

    @provide(scope=Scope.REQUEST)
    def get_admin_port(self, admin_client: AdminClient) -> AdminPort:
        return HttpAdminAdapter(admin_client)
