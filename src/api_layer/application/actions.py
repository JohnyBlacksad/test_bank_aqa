from collections.abc import Callable

import allure

from api_layer.domain.commands import (
    CreateUserCmd,
    DepositCmd,
    LoginCmd,
    RepayCreditCmd,
    RequestCreditCmd,
    TransferCmd,
)
from api_layer.domain.entities import (
    Account,
    AuthToken,
    Credit,
    Transaction,
    User,
)
from api_layer.domain.ports import (
    IAccountPort,
    IAdminPort,
    IAuthPort,
    ICreditPort,
)
from api_layer.domain.results import ActionResult

# TODO разделить файл на разные файлы в определенную директорию.

class AuthActions:
    def __init__(
            self,
            port: IAuthPort,
            on_token_issued: Callable[[str], None] | None = None,
        ) -> None:

        self._port = port
        self._on_token_issued = on_token_issued


    def login(
            self,
            cmd: LoginCmd,
        ) -> ActionResult[AuthToken]:

        with allure.step(f"Авторизация пользователя '{cmd.username}'"):
            result = self._port.login(cmd)
            if result.data is not None and self._on_token_issued is not None:
                self._on_token_issued(result.data.token)
            return result


class AdminActions:
    def __init__(
            self,
            port: IAdminPort,
        ) -> None:

        self._port = port


    def create_user(
            self,
            cmd: CreateUserCmd,
        ) -> ActionResult[User]:

        with allure.step(f"Создание пользователя '{cmd.username}' с ролью {cmd.role}"):
            return self._port.create_user(cmd)


    def get_users(self) -> ActionResult[list[User]]:

        with allure.step('Получение списка пользователей'):
            return self._port.get_users()

    
    def delete_user(
            self, 
            user_id: int
        ) -> ActionResult[None]:

        with allure.step(f"Удаление пользователя с ID={user_id}"):
            return self._port.delete_user(user_id)


    def delete_all_users(self) -> ActionResult[None]:

        with allure.step('Удаление всех пользователей'):
            return self._port.delete_all_users()


class AccountActions:
    '''Бизнес действия Accounts эндпойнтов'''

    def __init__(
            self,
            port: IAccountPort,
        ) -> None:
        
        self._port = port


    def create_account(self) -> ActionResult[Account]:

        with allure.step('Открытие банковского счета'):
            return self._port.create_account()


    def deposit(
            self, 
            cmd: DepositCmd
        ) -> ActionResult[Account]:

        with allure.step(f'Пополнение счета #{cmd.account_id} на сумму {cmd.amount}'):
            return self._port.deposit(cmd)


    def transfer(
            self, 
            cmd: TransferCmd
        ) -> ActionResult[None]:

        with allure.step(
            f"Перевод {cmd.amount} со счета #{cmd.from_account_id} на счет #{cmd.to_account_id}"
        ):
            return self._port.transfer(cmd)


    def get_transactions(
            self, 
            account_id: int
        ) -> ActionResult[list[Transaction]]:

        with allure.step(f"Получение истории транзакций по счету #{account_id}"):
            return self._port.get_transactions(account_id)


class CreditActions:
    '''Бизнес действия Credit эндпойнтов'''

    def __init__(
            self,
            port: ICreditPort,
        ) -> None:

        self._port = port


    def request_credit(
            self, 
            cmd: RequestCreditCmd
        ) -> ActionResult[Credit]:

        with allure.step(
            f"Оформление кредита на сумму {cmd.amount} (срок {cmd.term_months} мес.) на счет #{cmd.account_id}"
        ):
            return self._port.request_credit(cmd)


    def repay_credit(
            self,
            cmd: RepayCreditCmd,
        ) -> ActionResult[Credit]:

        with allure.step(f"Погашение кредита {cmd.credit_id} на сумму {cmd.amount} со счета {cmd.account_id}"):
            return self._port.repay_credit(cmd)


    def get_history(self) -> ActionResult[list[Credit]]:
        
        with allure.step('Получение кредитной истории пользователя'):
            return self._port.get_history()