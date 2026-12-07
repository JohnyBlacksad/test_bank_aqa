import allure
from typing import Literal, overload

from api.domain.models.auth_schema import (
    AuthUserRequestSchema,
    AuthUserResponseSchema,
)
from api.domain.models.accounts_schema import (
    CreateAccountResponseSchema,
    AccountDepositRequestSchema,
    AccountDepositResponseSchema,
    AccountGetTransactionsResponseSchema,
    AccountTransferRequestSchema,
    AccountTransferResponseSchema,
)
from api.domain.models.credit_models import (
    CreateCreditRequestSchema,
    CreateCreditResponseSchema,
    CreditHistoryResponseSchema,
    RepayCreditRequestSchema,
    RepayCreditResponseSchema,
)
from api.domain.models.response_wrapper import ResponseWrapper
from api.domain.ports.auth_port import AuthPort
from api.domain.ports.accounts_port import AccountsPort
from api.domain.ports.credit_port import CreditPort


class UserFacade:
    def __init__(
            self,
            auth_port: AuthPort,
            account_port: AccountsPort,
            credit_port: CreditPort,
        ) -> None:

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

        with allure.step(
            f"Запрос на авторизацию пользователя: "
            f"username='{request.username}'"
            ):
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
        ) -> CreateAccountResponseSchema | \
            ResponseWrapper[CreateAccountResponseSchema]:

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

        with allure.step(
                f"Запрос на пополнение аккаунта ID='{request.account_id}' "
                f"на сумму {request.amount}"
            ):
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
        ) -> AccountTransferResponseSchema | \
            ResponseWrapper[AccountTransferResponseSchema]:

        with allure.step(
                f"Перевод {request.amount} со счёта ID={request.from_account_id} "
                f"на счёт ID={request.to_account_id}"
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
        ) -> AccountGetTransactionsResponseSchema | \
            ResponseWrapper[AccountGetTransactionsResponseSchema]:

        with allure.step(
                "Запрос на получение списка транзакций аккаунта: "
                f"ID={account_id}"
            ):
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
        ) -> CreateCreditResponseSchema | \
            ResponseWrapper[CreateCreditResponseSchema]:

        with allure.step(
            "Запрос на кредит на аккаунт "
            f"ID={request.account_id} на сумму {request.amount}"    
        ): 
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
        ) -> RepayCreditResponseSchema | \
            ResponseWrapper[RepayCreditResponseSchema]:

        with allure.step(f"Погашение кредита ID={request.credit_id} "
                         f"на аккаунте ID={request.account_id} "
                         f"на сумму {request.amount}"):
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
        ) -> CreditHistoryResponseSchema | \
            ResponseWrapper[CreditHistoryResponseSchema]:

        with allure.step("Запрос на получение истории кредитов пользователя"):
            response = await self._credit_port.get_credit_history()
            return response.unwrap() if strict else response