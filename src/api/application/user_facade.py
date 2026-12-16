"""Фасад операций пользователя для тестов."""

from typing import Literal, overload

import allure

from api.domain.models.accounts_schema import (
    AccountDepositRequestSchema,
    AccountDepositResponseSchema,
    AccountGetTransactionsResponseSchema,
    AccountTransferRequestSchema,
    AccountTransferResponseSchema,
    CreateAccountResponseSchema,
)
from api.domain.models.auth_schema import (
    AuthUserRequestSchema,
    AuthUserResponseSchema,
)
from api.domain.models.credit_models import (
    CreateCreditRequestSchema,
    CreateCreditResponseSchema,
    CreditHistoryResponseSchema,
    RepayCreditRequestSchema,
    RepayCreditResponseSchema,
)
from api.domain.models.response_wrapper import ResponseWrapper
from api.domain.ports.accounts_port import AccountsPort
from api.domain.ports.auth_port import AuthPort
from api.domain.ports.credit_port import CreditPort


class UserFacade:
    """Прикладной слой операций пользователя.

    Объединяет авторизацию, аккаунты и кредиты в один фасад и оформляет каждое
    обращение как шаг Allure.
    """

    def __init__(
        self,
        auth_port: AuthPort,
        account_port: AccountsPort,
        credit_port: CreditPort,
    ) -> None:
        """Сохраняет порты пользователя.

        Args:
            auth_port: Порт авторизации.
            account_port: Порт операций с аккаунтами.
            credit_port: Порт кредитных операций.
        """
        self._auth_port = auth_port
        self._account_port = account_port
        self._credit_port = credit_port

    @overload
    async def authorization(
        self,
        request: AuthUserRequestSchema,
        *,
        strict: Literal[True] = True,
    ) -> AuthUserResponseSchema: ...

    @overload
    async def authorization(
        self,
        request: AuthUserRequestSchema,
        *,
        strict: Literal[False],
    ) -> ResponseWrapper[AuthUserResponseSchema]: ...

    async def authorization(
        self,
        request: AuthUserRequestSchema,
        *,
        strict: bool = True,
    ) -> AuthUserResponseSchema | ResponseWrapper[AuthUserResponseSchema]:
        """Авторизует пользователя.

        Args:
            request: Учётные данные пользователя.
            strict: Если `True`, вернуть полезную нагрузку; иначе обёртку `ResponseWrapper`.

        Returns:
            Ответ авторизации или обёртка ответа.
        """
        with allure.step(f"Запрос на авторизацию пользователя: username='{request.username}'"):
            response = await self._auth_port.authorization(request)
            return response.unwrap() if strict else response

    @overload
    async def account_create(
        self,
        *,
        strict: Literal[True] = True,
    ) -> CreateAccountResponseSchema: ...

    @overload
    async def account_create(
        self,
        *,
        strict: Literal[False],
    ) -> ResponseWrapper[CreateAccountResponseSchema]: ...

    async def account_create(
        self,
        *,
        strict: bool = True,
    ) -> CreateAccountResponseSchema | ResponseWrapper[CreateAccountResponseSchema]:
        """Создаёт аккаунт.

        Args:
            strict: Если `True`, вернуть полезную нагрузку; иначе обёртку `ResponseWrapper`.

        Returns:
            Созданный аккаунт или обёртка ответа.
        """
        with allure.step("Запрос на создание аккаунта"):
            response = await self._account_port.create_account()
            return response.unwrap() if strict else response

    @overload
    async def account_deposit(
        self,
        request: AccountDepositRequestSchema,
        *,
        strict: Literal[True] = True,
    ) -> AccountDepositResponseSchema: ...

    @overload
    async def account_deposit(
        self,
        request: AccountDepositRequestSchema,
        *,
        strict: Literal[False],
    ) -> ResponseWrapper[AccountDepositResponseSchema]: ...

    async def account_deposit(
        self,
        request: AccountDepositRequestSchema,
        *,
        strict: bool = True,
    ) -> AccountDepositResponseSchema | ResponseWrapper[AccountDepositResponseSchema]:
        """Пополняет аккаунт.

        Args:
            request: Данные пополнения, включая идентификатор аккаунта и сумму.
            strict: Если `True`, вернуть полезную нагрузку; иначе обёртку `ResponseWrapper`.

        Returns:
            Результат пополнения или обёртка ответа.
        """
        with allure.step(f"Запрос на пополнение аккаунта ID='{request.account_id}' на сумму {request.amount}"):
            response = await self._account_port.account_deposit(request)
            return response.unwrap() if strict else response

    @overload
    async def account_transfer(
        self,
        request: AccountTransferRequestSchema,
        *,
        strict: Literal[True] = True,
    ) -> AccountTransferResponseSchema: ...

    @overload
    async def account_transfer(
        self,
        request: AccountTransferRequestSchema,
        *,
        strict: Literal[False],
    ) -> ResponseWrapper[AccountTransferResponseSchema]: ...

    async def account_transfer(
        self,
        request: AccountTransferRequestSchema,
        *,
        strict: bool = True,
    ) -> AccountTransferResponseSchema | ResponseWrapper[AccountTransferResponseSchema]:
        """Переводит средства между аккаунтами.

        Args:
            request: Данные перевода, включая счёт-отправитель и счёт-получатель.
            strict: Если `True`, вернуть полезную нагрузку; иначе обёртку `ResponseWrapper`.

        Returns:
            Результат перевода или обёртка ответа.
        """
        with allure.step(
            f"Перевод {request.amount} со счёта ID={request.from_account_id} на счёт ID={request.to_account_id}"
        ):
            response = await self._account_port.account_transfer(request)
            return response.unwrap() if strict else response

    @overload
    async def account_transactions(
        self,
        account_id: int,
        *,
        strict: Literal[True] = True,
    ) -> AccountGetTransactionsResponseSchema: ...

    @overload
    async def account_transactions(
        self,
        account_id: int,
        *,
        strict: Literal[False],
    ) -> ResponseWrapper[AccountGetTransactionsResponseSchema]: ...

    async def account_transactions(
        self,
        account_id: int,
        *,
        strict: bool = True,
    ) -> AccountGetTransactionsResponseSchema | ResponseWrapper[AccountGetTransactionsResponseSchema]:
        """Возвращает список транзакций аккаунта.

        Args:
            account_id: Идентификатор аккаунта.
            strict: Если `True`, вернуть полезную нагрузку; иначе обёртку `ResponseWrapper`.

        Returns:
            Список транзакций или обёртка ответа.
        """
        with allure.step(f"Запрос на получение списка транзакций аккаунта: ID={account_id}"):
            response = await self._account_port.get_transactions_account(account_id)
            return response.unwrap() if strict else response

    @overload
    async def create_credit(
        self,
        request: CreateCreditRequestSchema,
        *,
        strict: Literal[True] = True,
    ) -> CreateCreditResponseSchema: ...

    @overload
    async def create_credit(
        self,
        request: CreateCreditRequestSchema,
        *,
        strict: Literal[False],
    ) -> ResponseWrapper[CreateCreditResponseSchema]: ...

    async def create_credit(
        self,
        request: CreateCreditRequestSchema,
        *,
        strict: bool = True,
    ) -> CreateCreditResponseSchema | ResponseWrapper[CreateCreditResponseSchema]:
        """Оформляет кредит на аккаунт.

        Args:
            request: Данные кредита, включая идентификатор аккаунта и сумму.
            strict: Если `True`, вернуть полезную нагрузку; иначе обёртку `ResponseWrapper`.

        Returns:
            Результат оформления кредита или обёртка ответа.
        """
        with allure.step(f"Запрос на кредит на аккаунт ID={request.account_id} на сумму {request.amount}"):
            response = await self._credit_port.create_credit(request)
            return response.unwrap() if strict else response

    @overload
    async def repay_credit(
        self,
        request: RepayCreditRequestSchema,
        *,
        strict: Literal[True] = True,
    ) -> RepayCreditResponseSchema: ...

    @overload
    async def repay_credit(
        self,
        request: RepayCreditRequestSchema,
        *,
        strict: Literal[False],
    ) -> ResponseWrapper[RepayCreditResponseSchema]: ...

    async def repay_credit(
        self,
        request: RepayCreditRequestSchema,
        *,
        strict: bool = True,
    ) -> RepayCreditResponseSchema | ResponseWrapper[RepayCreditResponseSchema]:
        """Погашает кредит.

        Args:
            request: Данные погашения, включая идентификатор кредита и сумму.
            strict: Если `True`, вернуть полезную нагрузку; иначе обёртку `ResponseWrapper`.

        Returns:
            Результат погашения или обёртка ответа.
        """
        with allure.step(
            f"Погашение кредита ID={request.credit_id} на аккаунте ID={request.account_id} на сумму {request.amount}"
        ):
            response = await self._credit_port.repay_credit(request)
            return response.unwrap() if strict else response

    @overload
    async def get_credit_history(
        self,
        *,
        strict: Literal[True] = True,
    ) -> CreditHistoryResponseSchema: ...

    @overload
    async def get_credit_history(
        self,
        *,
        strict: Literal[False],
    ) -> ResponseWrapper[CreditHistoryResponseSchema]: ...

    async def get_credit_history(
        self,
        *,
        strict: bool = True,
    ) -> CreditHistoryResponseSchema | ResponseWrapper[CreditHistoryResponseSchema]:
        """Возвращает историю кредитов пользователя.

        Args:
            strict: Если `True`, вернуть полезную нагрузку; иначе обёртку `ResponseWrapper`.

        Returns:
            История кредитов или обёртка ответа.
        """
        with allure.step("Запрос на получение истории кредитов пользователя"):
            response = await self._credit_port.get_credit_history()
            return response.unwrap() if strict else response
