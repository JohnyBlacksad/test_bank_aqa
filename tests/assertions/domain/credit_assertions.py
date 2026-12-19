"""Проверки кредитных операций."""

from decimal import Decimal

from api.domain.models.credit_models import (
    CreateCreditRequestSchema,
    CreateCreditResponseSchema,
    CreditHistoryResponseSchema,
    RepayCreditResponseSchema,
)
from tests.assertions.base_assertions import BaseAssertions


class CreditAssertions(BaseAssertions):
    """Проверки ответов кредитных операций."""

    def credit_created(
        self,
        actual: CreateCreditResponseSchema,
        expected_request: CreateCreditRequestSchema,
    ) -> None:
        """Проверяет, что созданный кредит повторяет запрос.

        Args:
            actual: Ответ создания кредита.
            expected_request: Запрос на создание кредита.
        """
        self.primitives.gt(msg="ID кредита > 0", actual=actual.credit_id, min_value=0)
        self.primitives.equals(msg="ID аккаунта подтверждён", actual=actual.id, expected=expected_request.account_id)
        self.primitives.equals(msg="Сумма подтверждена", actual=actual.amount, expected=expected_request.amount)
        self.primitives.equals(
            msg="Срок подтверждён",
            actual=actual.term_months,
            expected=expected_request.term_months,
        )

    def credit_repaid(
        self,
        actual: RepayCreditResponseSchema,
        expected_credit_id: int,
        expected_amount: Decimal,
    ) -> None:
        """Проверяет погашение кредита.

        Args:
            actual: Ответ погашения кредита.
            expected_credit_id: Ожидаемый идентификатор кредита.
            expected_amount: Ожидаемая внесённая сумма.
        """
        self.primitives.equals(msg="ID кредита подтверждён", actual=actual.credit_id, expected=expected_credit_id)
        self.primitives.equals(
            msg=f"Внесённая сумма == {expected_amount}",
            actual=actual.amount_deposited,
            expected=expected_amount,
        )

    def history_contains_credit_id(
        self,
        actual: CreditHistoryResponseSchema,
        expected_credit_id: int,
    ) -> None:
        """Проверяет наличие кредита в истории.

        Args:
            actual: Ответ с историей кредитов.
            expected_credit_id: Ожидаемый идентификатор кредита.
        """
        credit_ids = {credit.credit_id for credit in actual.credits}
        self.collections.subset(
            msg=f"В истории кредитов есть кредит id={expected_credit_id}",
            actual=credit_ids,
            expected={expected_credit_id},
        )

    def history_contains_credit(
        self,
        actual: CreditHistoryResponseSchema,
        expected_credit_id: int,
        expected_request: CreateCreditRequestSchema,
    ) -> None:
        """Проверяет, что история кредитов содержит кредит с данными заявки.

        Args:
            actual: Ответ с историей кредитов.
            expected_credit_id: Идентификатор проверяемого кредита.
            expected_request: Заявка, по которой кредит был оформлен.
        """
        entries = {(item.credit_id, item.account_id, item.amount, item.term_months) for item in actual.credits}

        self.collections.subset(
            msg=f"В истории есть кредит id={expected_credit_id} с данными заявки",
            actual=entries,
            expected={
                (
                    expected_credit_id,
                    expected_request.account_id,
                    expected_request.amount,
                    expected_request.term_months,
                )
            },
        )
