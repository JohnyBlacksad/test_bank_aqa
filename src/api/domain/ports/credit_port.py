from typing import Protocol

from api.domain.models.credit_models import (
    CreateCreditRequestSchema,
    CreateCreditResponseSchema,
    CreditHistoryResponseSchema,
    RepayCreditRequestSchema,
    RepayCreditResponseSchema,
)
from api.domain.models.response_wrapper import ResponseWrapper


class CreditPort(Protocol):
    async def create_credit(
            self,
            request: CreateCreditRequestSchema,
        ) -> ResponseWrapper[CreateCreditResponseSchema]: ...

    async def repay_credit(
            self,
            request: RepayCreditRequestSchema,
        ) -> ResponseWrapper[RepayCreditResponseSchema]: ...

    async def get_credit_history(self) -> ResponseWrapper[CreditHistoryResponseSchema]: ...
