"""HTTP-адаптер операций с кредитами."""

from typing import ClassVar

from pydantic import TypeAdapter

from api.domain.models.credit_models import (
    CreateCreditRequestSchema,
    CreateCreditResponseSchema,
    CreditHistoryResponseSchema,
    RepayCreditRequestSchema,
    RepayCreditResponseSchema,
)
from api.domain.models.response_wrapper import ResponseWrapper
from api.infrastructure.http.base_client.http_base_client import HttpBaseClient
from api.registries.http_api_endpoints import CreditEndpoints


class HttpCreditAdapter:
    """HTTP-адаптер операций с кредитами.

    Реализует контракт `CreditPort`, делегируя запросы `HttpBaseClient`.
    """

    _CREATE_CREDIT: ClassVar[TypeAdapter[CreateCreditResponseSchema]] = TypeAdapter(CreateCreditResponseSchema)
    _HISTORY: ClassVar[TypeAdapter[CreditHistoryResponseSchema]] = TypeAdapter(CreditHistoryResponseSchema)
    _REPAY: ClassVar[TypeAdapter[RepayCreditResponseSchema]] = TypeAdapter(RepayCreditResponseSchema)

    def __init__(self, http: HttpBaseClient) -> None:
        """Сохраняет клиент для выполнения запросов.

        Args:
            http: HTTP-клиент, выполняющий запросы.
        """
        self._http = http

    async def create_credit(
        self,
        request: CreateCreditRequestSchema,
    ) -> ResponseWrapper[CreateCreditResponseSchema]:
        """Отправляет запрос на оформление кредита.

        Args:
            request: Сумма кредита и срок в месяцах (`CreateCreditRequestSchema`).

        Returns:
            ResponseWrapper[CreateCreditResponseSchema]: Обёртка ответа транспорта.
        """
        return await self._http.post(
            CreditEndpoints.CREATE_CREDIT,
            self._CREATE_CREDIT,
            payload=request,
        )

    async def repay_credit(
        self,
        request: RepayCreditRequestSchema,
    ) -> ResponseWrapper[RepayCreditResponseSchema]:
        """Отправляет запрос на погашение кредита.

        Args:
            request: Кредит, аккаунт и сумма погашения (`RepayCreditRequestSchema`).

        Returns:
            ResponseWrapper[RepayCreditResponseSchema]: Обёртка ответа транспорта.
        """
        return await self._http.post(
            CreditEndpoints.PAY_CREDIT,
            self._REPAY,
            payload=request,
        )

    async def get_credit_history(self) -> ResponseWrapper[CreditHistoryResponseSchema]:
        """Отправляет запрос на получение истории кредитов.

        Returns:
            ResponseWrapper[CreditHistoryResponseSchema]: Обёртка ответа транспорта.
        """
        return await self._http.get(
            CreditEndpoints.CREDIT_HISTORY,
            self._HISTORY,
        )
