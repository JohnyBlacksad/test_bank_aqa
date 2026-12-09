from collections.abc import Sequence
from decimal import Decimal
from typing import Self

import pytest

from api.domain.models.accounts_schema import (
    AccountGetTransactionsResponseSchema,
    CreateAccountResponseSchema,
)
from tests.assertions.base_assertions import BaseAssertions
from tests.config import VerificationSettings


class AccountAssertions(BaseAssertions):
    def __init__(
        self,
        subtests: pytest.Subtests,
        settings: VerificationSettings,
        account: CreateAccountResponseSchema,
    ) -> None:
        super().__init__(subtests, settings)
        self._account = account

    def has_valid_id(self) -> Self:
        self.primitives.is_instance(msg="Account ID is integer", actual=self._account.id, expected_type=int)
        self.primitives.gt(
            msg="Account ID is positive",
            actual=self._account.id,
            min_value=0,
        )
        return self

    def has_valid_number(self) -> Self:
        self.primitives.gt(
            msg="Account number is not empty",
            actual=len(self._account.number),
            min_value=0,
        )
        return self

    def has_initial_balance(self, expected: Decimal) -> Self:
        self.primitives.equals(
            msg=f"Account balance is equal {expected}",
            actual=self._account.balance,
            expected=expected,
        )
        return self


class TransactionListAssertions(BaseAssertions):
    def __init__(
        self,
        subtests: pytest.Subtests,
        settings: VerificationSettings,
        transactions: AccountGetTransactionsResponseSchema,
    ) -> None:
        super().__init__(subtests, settings)
        self._transactions = transactions

    def has_transactions_count(self, expected: int) -> Self:
        self.collections.has_length(
            msg=f"Count account transactions equal {expected}",
            items=self._transactions.transactions,
            expected_len=expected,
        )
        return self

    def has_transaction_types(self, expected: Sequence[str]) -> Self:
        set_expected = set(expected)
        self.collections.all_match(
            msg="All account transactions in expected set",
            items=self._transactions.transactions,
            predicate=lambda tx: tx.type in set_expected,
        )
        return self

    def matches_operations(self, expected: Sequence[tuple[str, Decimal]]) -> Self:
        actual = sorted((tx.type, tx.amount) for tx in self._transactions.transactions)
        expected_sorted = sorted(expected)
        self.primitives.equals(
            msg="All transactions equal expected transaction list",
            actual=actual,
            expected=expected_sorted,
        )
        return self
