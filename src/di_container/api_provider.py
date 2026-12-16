"""Поставщики зависимостей для контейнера внедрения."""

from collections.abc import AsyncIterable

import httpx
from dishka import Provider, Scope, provide

from api.application.admin_facade import AdminFacade
from api.application.user_facade import UserFacade
from api.domain.ports.accounts_port import AccountsPort
from api.domain.ports.admin_port import AdminPort
from api.domain.ports.auth_port import AuthPort
from api.domain.ports.credit_port import CreditPort
from api.infrastructure.http.adapters.accounts_adapter import HttpAccountsAdapter
from api.infrastructure.http.adapters.admin_adapter import HttpAdminAdapter
from api.infrastructure.http.adapters.auth_adapter import HttpAuthAdapter
from api.infrastructure.http.adapters.credit_adapter import HttpCreditAdapter
from api.infrastructure.http.base_client.http_base_client import HttpBaseClient
from api.infrastructure.tracing.formatter import PayloadFormatter
from api.infrastructure.tracing.tracer import TraceLogger
from api.platform.config import ApiSettings

ADMIN_COMPONENT = "admin"
USER_COMPONENT = "user"


class CommonProvider(Provider):
    """Поставщики общих зависимостей приложения.

    Отдаёт настройки, форматтер тел и логгер трассировки в области `APP`.
    """

    @provide(scope=Scope.APP)
    def get_api_settings(self) -> ApiSettings:
        """Создаёт настройки API из переменных окружения.

        Returns:
            ApiSettings: Настройки API.
        """
        return ApiSettings()

    @provide(scope=Scope.APP)
    def get_payload_formatter(self, settings: ApiSettings) -> PayloadFormatter:
        """Создаёт форматтер тел с лимитом из настроек.

        Args:
            settings: Настройки API.

        Returns:
            PayloadFormatter: Форматтер тел для логов.
        """
        return PayloadFormatter(body_limit=settings.log_body_limit)

    @provide(scope=Scope.APP)
    def get_trace_logger(self, settings: ApiSettings, formatter: PayloadFormatter) -> TraceLogger:
        """Создаёт логгер трассировки запросов.

        Args:
            settings: Настройки API.
            formatter: Форматтер тел для логов.

        Returns:
            TraceLogger: Логгер трассировки.
        """
        return TraceLogger(
            header_name=settings.trace_header_name,
            level=settings.log_level,
            formatter=formatter,
        )


class HttpProvider(CommonProvider):
    """Поставщики HTTP-зависимостей в области `REQUEST`."""

    @provide(scope=Scope.REQUEST)
    async def get_http_client(self, settings: ApiSettings) -> AsyncIterable[httpx.AsyncClient]:
        """Создаёт асинхронный HTTP-клиент и закрывает его после запроса.

        Args:
            settings: Настройки API с базовым URL и таймаутом.

        Yields:
            httpx.AsyncClient: Клиент с настроенным базовым URL.
        """
        async with httpx.AsyncClient(
            base_url=settings.base_url,
            timeout=settings.timeout,
        ) as client:
            yield client

    @provide(scope=Scope.REQUEST)
    def get_http_base_client(self, client: httpx.AsyncClient, tracer: TraceLogger) -> HttpBaseClient:
        """Создаёт базовый HTTP-клиент поверх `httpx`-клиента.

        Args:
            client: Асинхронный HTTP-клиент.
            tracer: Логгер трассировки запросов.

        Returns:
            HttpBaseClient: Базовый клиент для адаптеров.
        """
        return HttpBaseClient(client, tracer)


class AdminProvider(HttpProvider):
    """Поставщики администраторских портов и фасада."""

    admin_port = provide(HttpAdminAdapter, scope=Scope.REQUEST, provides=AdminPort)
    auth_port = provide(HttpAuthAdapter, scope=Scope.REQUEST, provides=AuthPort)
    admin_facade = provide(AdminFacade, scope=Scope.REQUEST)


class UserProvider(HttpProvider):
    """Поставщики пользовательских портов и фасада."""

    auth_port = provide(HttpAuthAdapter, scope=Scope.REQUEST, provides=AuthPort)
    accounts_port = provide(HttpAccountsAdapter, scope=Scope.REQUEST, provides=AccountsPort)
    credit_port = provide(HttpCreditAdapter, scope=Scope.REQUEST, provides=CreditPort)
    user_facade = provide(UserFacade, scope=Scope.REQUEST)
