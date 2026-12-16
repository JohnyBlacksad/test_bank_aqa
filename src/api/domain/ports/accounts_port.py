"""Порт доступа к операциям над банковскими счетами."""

from typing import Protocol

from api.domain.models.accounts_schema import (
    AccountDepositRequestSchema,
    AccountDepositResponseSchema,
    AccountGetTransactionsResponseSchema,
    AccountTransferRequestSchema,
    AccountTransferResponseSchema,
    CreateAccountResponseSchema,
)
from api.domain.models.response_wrapper import ResponseWrapper


class AccountsPort(Protocol):
    """Контракт операций над банковскими счетами.

    Реализации возвращают `ResponseWrapper`, а не готовые DTO:
    признак неуспеха ответа проверяется вызывающим кодом до вызова `unwrap()`.
    """

    async def create_account(self) -> ResponseWrapper[CreateAccountResponseSchema]:
        """Создает новый банковский счет для текущего авторизованного пользователя.

        Returns:
            ResponseWrapper[CreateAccountResponseSchema]: Обёртка с данными созданного
            счета в поле `data` при успехе (`is_success=True`), иначе `None`
            с описанием ошибки в `error_message`.
        """
        ...

    async def account_deposit(
        self,
        request: AccountDepositRequestSchema,
    ) -> ResponseWrapper[AccountDepositResponseSchema]:
        """Пополняет баланс указанного счета на заданную сумму.

        Args:
            request: Данные для пополнения баланса счета (`AccountDepositRequestSchema`).

        Returns:
            ResponseWrapper[AccountDepositResponseSchema]: Обёртка с обновленными
            данными счета в поле `data` при успехе (`is_success=True`), иначе `None`
            с описанием ошибки в `error_message`.
        """
        ...

    async def account_transfer(
        self,
        request: AccountTransferRequestSchema,
    ) -> ResponseWrapper[AccountTransferResponseSchema]:
        """Переводит средства со счета `request.from_account_id` на `request.to_account_id`.

        Args:
            request: Данные для перевода средств между счетами (`AccountTransferRequestSchema`).

        Returns:
            ResponseWrapper[AccountTransferResponseSchema]: Обёртка с результатом
            перевода в поле `data` при успехе (`is_success=True`), иначе `None`
            с описанием ошибки в `error_message`.
        """
        ...

    async def get_transactions_account(
        self,
        account_id: int,
    ) -> ResponseWrapper[AccountGetTransactionsResponseSchema]:
        """Возвращает информацию о счете и историю всех его транзакций.

        Args:
            account_id: ID банковского счета.

        Returns:
            ResponseWrapper[AccountGetTransactionsResponseSchema]: Обёртка со счетом
            и списком транзакций в поле `data` при успехе (`is_success=True`), иначе
            `None` с описанием ошибки в `error_message`.
        """
        ...
