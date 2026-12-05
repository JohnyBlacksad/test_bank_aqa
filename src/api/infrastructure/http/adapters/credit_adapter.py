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
from api.infrastructure.http.enums.api_endpoints import CreditEndpoints


class HttpCreditAdapter:
    _CREATE_CREDIT: ClassVar[TypeAdapter[CreateCreditResponseSchema]] = TypeAdapter(CreateCreditResponseSchema)
    _HISTORY: ClassVar[TypeAdapter[CreditHistoryResponseSchema]] = TypeAdapter(CreditHistoryResponseSchema)
    _REPAY: ClassVar[TypeAdapter[RepayCreditResponseSchema]] = TypeAdapter(RepayCreditResponseSchema)


    def __init__(self, http: HttpBaseClient) -> None:
        self._http = http

    async def create_credit(
            self,
            request: CreateCreditRequestSchema,
        ) -> ResponseWrapper[CreateCreditResponseSchema]:
        return await self._http.post(
            CreditEndpoints.CREATE_CREDIT,
            self._CREATE_CREDIT,
            payload=request,
        )

    async def repay_credit(
            self,
            request: RepayCreditRequestSchema,
    ) -> ResponseWrapper[RepayCreditResponseSchema]:
        return await self._http.post(
            CreditEndpoints.PAY_CREDIT,
            self._REPAY,
            payload=request,
        )

    async def get_credit_history(self) -> ResponseWrapper[CreditHistoryResponseSchema]:
        return await self._http.get(
            CreditEndpoints.CREDIT_HISTORY,
            self._HISTORY,
        )
