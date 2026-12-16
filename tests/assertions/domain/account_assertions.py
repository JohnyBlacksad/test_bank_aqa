"""Проверки операций с аккаунтами."""

from collections.abc import Sequence
from decimal import Decimal

from api.domain.models.accounts_schema import (
    AccountDepositResponseSchema,
    AccountGetTransactionsResponseSchema,
    AccountTransferResponseSchema,
    CreateAccountResponseSchema,
)
from tests.assertions.base_assertions import BaseAssertions


class AccountAssertions(BaseAssertions):
    """Проверки ответов операций с аккаунтами."""

    def account_created(self, actual: CreateAccountResponseSchema) -> None:
        """Проверяет ответ на создание аккаунта.

        Args:
            actual: Ответ создания аккаунта.
        """
        self.primitives.is_instance(msg="Account ID is int", actual=actual.id, expected_type=int)
        self.primitives.gt(msg="Account ID > 0", actual=actual.id, min_value=0)
        self.primitives.is_not_none(msg="Account number is present", actual=actual.number)
        self.primitives.gt(msg="Account number is not empty", actual=len(actual.number), min_value=0)
        self.primitives.is_true(msg="New account balance is non-negative", condition=actual.balance >= Decimal(0))

    def deposit_applied(
        self,
        actual: AccountDepositResponseSchema,
        deposited_amount: Decimal,
        previos_balance: Decimal,
    ) -> None:
        """Проверяет, что баланс вырос на сумму пополнения.

        Args:
            actual: Ответ пополнения.
            deposited_amount: Сумма пополнения.
            previos_balance: Баланс до пополнения.
        """
        self.primitives.equals(
            msg=f"Balance increased by deposit {deposited_amount}",
            actual=actual.balance,
            expected=previos_balance + deposited_amount,
        )

    def transfer_applied(
        self,
        actual: AccountTransferResponseSchema,
        expected_from_id: int,
        expected_to_id: int,
        amount: Decimal,
        previous_from_balace: Decimal,
    ) -> None:
        """Проверяет, что перевод отражён в ответе.

        Сверяет идентификаторы счетов и уменьшение баланса отправителя.

        Args:
            actual: Ответ перевода.
            expected_from_id: Ожидаемый идентификатор счёта-отправителя.
            expected_to_id: Ожидаемый идентификатор счёта-получателя.
            amount: Сумма перевода.
            previous_from_balace: Баланс отправителя до перевода.
        """
        self.primitives.equals(
            msg="From account ID echoed",
            actual=actual.from_account_id,
            expected=expected_from_id,
        )
        self.primitives.equals(
            msg="To account ID echoed",
            actual=actual.to_account_id,
            expected=expected_to_id,
        )
        self.primitives.equals(
            msg=f"From balance decreased by {amount}",
            actual=actual.from_account_id_balance,
            expected=previous_from_balace - amount,
        )

    def transactions_contain_types(
        self,
        actual: AccountGetTransactionsResponseSchema,
        expected_types: set[str],
    ) -> None:
        """Проверяет, что среди транзакций есть ожидаемые типы операций.

        Args:
            actual: Ответ со списком транзакций.
            expected_types: Ожидаемые типы операций.
        """
        actual_types = {tx.type for tx in actual.transactions}
        self.collections.subset(
            msg=f"Transactions contain types {sorted(expected_types)}",
            actual=actual_types,
            expected=expected_types,
        )

    def transactions_count(self, actual: AccountGetTransactionsResponseSchema, expected: int) -> None:
        """Проверяет количество транзакций.

        Args:
            actual: Ответ со списком транзакций.
            expected: Ожидаемое количество транзакций.
        """
        self.collections.has_length(
            msg=f"Transactions count == {expected}",
            items=actual.transactions,
            expected_len=expected,
        )

    def transactions_match_operations(
        self,
        actual: AccountGetTransactionsResponseSchema,
        expected: Sequence[tuple[str, Decimal]],
    ) -> None:
        """Проверяет, что набор операций совпадает с ожидаемым.

        Порядок не важен: обе последовательности сортируются перед сравнением.

        Args:
            actual: Ответ со списком транзакций.
            expected: Ожидаемые пары «тип операции, сумма».
        """
        actual_ops = sorted((tx.type, tx.amount) for tx in actual.transactions)
        self.primitives.equals(
            msg="Transactions match expected operations",
            actual=actual_ops,
            expected=sorted(expected),
        )
