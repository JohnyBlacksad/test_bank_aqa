from typing import Protocol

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
from api_layer.domain.results import ActionResult


class IAuthPort(Protocol):
    '''Контракт реализации интерфейса авторизации'''
    def login(self, cmd: LoginCmd) -> ActionResult[AuthToken]: ...


class IAdminPort(Protocol):
    '''Контракт реализации интерфейса admin-endpoints'''
    def create_user(self, cmd: CreateUserCmd) -> ActionResult[User]: ...
    def get_users(self) -> ActionResult[list[User]]: ...
    def delete_user(self, user_id: int) -> ActionResult[None]: ...
    def delete_all_users(self) -> ActionResult[None]: ...


class IAccountPort(Protocol):
    '''Контракт реализации интерфейса Accounts-endpoints'''
    def create_account(self) -> ActionResult[Account]: ...
    def deposit(self, cmd: DepositCmd) -> ActionResult[Account]: ...
    def transfer(self, cmd: TransferCmd) -> ActionResult[None]: ...
    def get_transactions(self, account_id: int) -> ActionResult[list[Transaction]]: ...


class ICreditPort(Protocol):
    '''Контракт реализации интерфейса Credit-endpoints'''
    def request_credit(self, cmd: RequestCreditCmd) -> ActionResult[Credit]: ...
    def repay_credit(self, cmd: RepayCreditCmd) -> ActionResult[Credit]: ...
    def get_history(self) -> ActionResult[list[Credit]]: ...


class IBankRepository(Protocol):
    '''Контракт реализации интерфейса взаимодействия с БД'''
    def get_user_by_id(self, user_id: int) -> User | None: ...
    def get_account_by_id(self, account_id: int) -> Account | None: ...
    def get_credit_by_id(self, credit_id: int) -> Credit | None: ...