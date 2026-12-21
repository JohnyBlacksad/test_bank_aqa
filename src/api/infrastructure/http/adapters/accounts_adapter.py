"""HTTP-адаптер операций над счетами."""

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
from api.registries.http_api_endpoints import AccountEndpoints


class HttpAccountsAdapter:
    """HTTP-адаптер операций над счетами.

    Реализует контракт `AccountsPort`, делегируя запросы `HttpBaseClient`.
    """

    _CREATE_ACCOUNT: ClassVar[TypeAdapter[CreateAccountResponseSchema]] = TypeAdapter(CreateAccountResponseSchema)
    _DEPOSIT: ClassVar[TypeAdapter[AccountDepositResponseSchema]] = TypeAdapter(AccountDepositResponseSchema)
    _TRANSACTIONS: ClassVar[TypeAdapter[AccountGetTransactionsResponseSchema]] = TypeAdapter(
        AccountGetTransactionsResponseSchema
    )
    _TRANSFER: ClassVar[TypeAdapter[AccountTransferResponseSchema]] = TypeAdapter(AccountTransferResponseSchema)

    def __init__(self, http: HttpBaseClient) -> None:
        """Сохраняет клиент для выполнения запросов.

        Args:
            http: HTTP-клиент, выполняющий запросы.
        """
        self._http = http

    async def create_account(self) -> ResponseWrapper[CreateAccountResponseSchema]:
        """Отправляет запрос на создание аккаунта.

        Returns:
            ResponseWrapper[CreateAccountResponseSchema]: Обёртка ответа транспорта.
        """
        return await self._http.post(
            AccountEndpoints.CREATE_ACCOUNT,
            self._CREATE_ACCOUNT,
        )

    async def account_deposit(
        self,
        request: AccountDepositRequestSchema,
    ) -> ResponseWrapper[AccountDepositResponseSchema]:
        """Отправляет запрос на пополнение баланса счета.

        Args:
            request: Данные пополнения (`AccountDepositRequestSchema`).

        Returns:
            ResponseWrapper[AccountDepositResponseSchema]: Обёртка ответа транспорта.
        """
        return await self._http.post(AccountEndpoints.DEPOSIT, self._DEPOSIT, payload=request)

    async def account_transfer(
        self, request: AccountTransferRequestSchema
    ) -> ResponseWrapper[AccountTransferResponseSchema]:
        """Отправляет запрос на перевод средств между счетами.

        Args:
            request: Данные перевода (`AccountTransferRequestSchema`).

        Returns:
            ResponseWrapper[AccountTransferResponseSchema]: Обёртка ответа транспорта.
        """
        return await self._http.post(
            AccountEndpoints.TRANSFER,
            self._TRANSFER,
            payload=request,
        )

    async def get_transactions_account(self, account_id: int) -> ResponseWrapper[AccountGetTransactionsResponseSchema]:
        """Отправляет запрос на получение счета и его истории транзакций.

        Args:
            account_id: ID аккаунта, историю которого нужно получить.

        Returns:
            ResponseWrapper[AccountGetTransactionsResponseSchema]: Обёртка ответа транспорта.
        """
        return await self._http.get(AccountEndpoints.TRANSACTIONS.format(account_id=account_id), self._TRANSACTIONS)
