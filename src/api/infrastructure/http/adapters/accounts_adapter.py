from typing import ClassVar

from pydantic import TypeAdapter

from api.domain.models.accounts_schema import (
    AccountDepositRequestSchema,
    AccountDepositResponseSchema,
    AccountGetTransactionsResponseSchema,
    AccountTransferRequestSchema,
    AccountTransferResponseSchema,
    CreateAccountResponseSchema,
)
from api.domain.models.response_wrapper import ResponseWrapper
from api.infrastructure.http.base_client.http_base_client import HttpBaseClient
from api.infrastructure.http.enums.api_endpoints import AccountEndpoints


class HttpAccountsAdapter:
    _CREATE_ACCOUNT: ClassVar[TypeAdapter[CreateAccountResponseSchema]] = \
        TypeAdapter(CreateAccountResponseSchema)
    _DEPOSIT: ClassVar[TypeAdapter[AccountDepositResponseSchema]] = \
        TypeAdapter(AccountDepositResponseSchema)
    _TRANSACTIONS: ClassVar[TypeAdapter[AccountGetTransactionsResponseSchema]] = \
        TypeAdapter(AccountGetTransactionsResponseSchema)
    _TRANSFER: ClassVar[TypeAdapter[AccountTransferResponseSchema]] = \
        TypeAdapter(AccountTransferResponseSchema)

    def __init__(self, http: HttpBaseClient) -> None:
        self._http = http

    async def create_account(self) -> ResponseWrapper[CreateAccountResponseSchema]:
        return await self._http.post(
            AccountEndpoints.CREATE_ACCOUNT,
            self._CREATE_ACCOUNT,
        )

    async def account_deposit(
            self,
            request: AccountDepositRequestSchema,
    ) -> ResponseWrapper[AccountDepositResponseSchema]:
        return await self._http.post(
            AccountEndpoints.DEPOSIT,
            self._DEPOSIT,
            payload=request
        )

    async def account_transfer(
            self,
            request: AccountTransferRequestSchema
        ) -> ResponseWrapper[AccountTransferResponseSchema]:
        return await self._http.post(
            AccountEndpoints.TRANSFER,
            self._TRANSFER,
            payload=request,
        )

    async def get_transactions_account(
            self,
            account_id: int
        ) -> ResponseWrapper[AccountGetTransactionsResponseSchema]:

        return await self._http.get(
            AccountEndpoints.TRANSACTIONS.format(account_id=account_id),
            self._TRANSACTIONS
        )
