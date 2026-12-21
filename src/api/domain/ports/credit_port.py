"""Порт операций с кредитами."""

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
    """Контракт операций оформления и погашения кредита.

    Реализации возвращают `ResponseWrapper`, а не готовые DTO:
    признак неуспеха ответа проверяется вызывающим кодом до вызова `unwrap()`.
    """

    async def create_credit(
        self,
        request: CreateCreditRequestSchema,
    ) -> ResponseWrapper[CreateCreditResponseSchema]:
        """Оформляет кредит для указанного аккаунта.

        Args:
            request: Сумма кредита и срок в месяцах (`CreateCreditRequestSchema`).

        Returns:
            ResponseWrapper[CreateCreditResponseSchema]: Обёртка с данными кредита
            (`credit_id`, `amount`, `term_months`, `balance`) в поле `data` при успехе
            (`is_success=True`), иначе `None` с описанием ошибки в `error_message`.
        """
        ...

    async def repay_credit(
        self,
        request: RepayCreditRequestSchema,
    ) -> ResponseWrapper[RepayCreditResponseSchema]:
        """Погашает кредит на заданную сумму.

        Args:
            request: Кредит, аккаунт и сумма погашения (`RepayCreditRequestSchema`).

        Returns:
            ResponseWrapper[RepayCreditResponseSchema]: Обёртка с `credit_id` и
            `amount_deposited` в поле `data` при успехе (`is_success=True`), иначе `None`
            с описанием ошибки в `error_message`.
        """
        ...

    async def get_credit_history(self) -> ResponseWrapper[CreditHistoryResponseSchema]:
        """Возвращает историю кредитов пользователя.

        Returns:
            ResponseWrapper[CreditHistoryResponseSchema]: Обёртка с `user_id` и массивом
            `CreditSchema` в поле `data` при успехе (`is_success=True`), иначе `None`
            с описанием ошибки в `error_message`.
        """
        ...
