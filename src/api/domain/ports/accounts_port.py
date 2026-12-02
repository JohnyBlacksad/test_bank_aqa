from typing import Protocol

from api.domain.models.accounts_schema import (
    CreateAccountResponseSchema,
    AccountDepositRequestSchema,
    AccountDepositResponseSchema,
    AccountGetTransactionsResponseSchema,
    AccountTransferRequestSchema,
    AccountTransferResponseSchema
)
from api.domain.models.response_wrapper import ResponseWrapper


class AccountsPort(Protocol):
    async def create_account(self) -> ResponseWrapper[CreateAccountResponseSchema]:...

    async def account_deposit(
            self, 
            request: AccountDepositRequestSchema,
        ) -> ResponseWrapper[AccountDepositResponseSchema]: ...

    async def account_transfer(
            self, 
            request: AccountTransferRequestSchema,
        ) -> ResponseWrapper[AccountTransferResponseSchema]: ...

    async def get_transactions_account(
            self, 
            account_id: int,
        ) -> ResponseWrapper[AccountGetTransactionsResponseSchema]: ...