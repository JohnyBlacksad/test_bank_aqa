from collections.abc import Sequence

import pytest

from api.domain.models.accounts_schema import AccountGetTransactionsResponseSchema, CreateAccountResponseSchema
from api.domain.models.admin_schema import CreateUserResponseSchema, GetUsersResponseSchema
from api.domain.models.auth_schema import AuthUserResponseSchema
from api.domain.models.response_wrapper import ResponseWrapper
from tests.assertions.domain.account import AccountAssertions, TransactionListAssertions
from tests.assertions.domain.user import AuthAssertions, UserAssertions, UserListAssertions
from tests.assertions.transport.response import ResponseAssertions
from tests.config import VerificationSettings


class AssertManager:
    def __init__(
        self,
        subtests: pytest.Subtests,
        settings: VerificationSettings,
    ) -> None:
        self._subtests = subtests
        self._settings = settings

    def response[PayloadT](
        self,
        wrapper: ResponseWrapper[PayloadT],
    ) -> ResponseAssertions[PayloadT]:
        return ResponseAssertions(
            subtests=self._subtests,
            settings=self._settings,
            wrapper=wrapper,
        )

    def auth(
        self,
        auth_response: AuthUserResponseSchema,
    ) -> AuthAssertions:
        return AuthAssertions(
            subtests=self._subtests,
            settings=self._settings,
            auth_response=auth_response,
        )

    def user(self, user: CreateUserResponseSchema) -> UserAssertions:
        return UserAssertions(
            subtests=self._subtests,
            settings=self._settings,
            user=user,
        )

    def user_list(self, users: Sequence[GetUsersResponseSchema]) -> UserListAssertions:
        return UserListAssertions(subtests=self._subtests, settings=self._settings, users=users)

    def account(self, account: CreateAccountResponseSchema) -> AccountAssertions:
        return AccountAssertions(
            subtests=self._subtests,
            settings=self._settings,
            account=account,
        )

    def transactions(self, transactions: AccountGetTransactionsResponseSchema) -> TransactionListAssertions:
        return TransactionListAssertions(
            subtests=self._subtests,
            settings=self._settings,
            transactions=transactions,
        )
