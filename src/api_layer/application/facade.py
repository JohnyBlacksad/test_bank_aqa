from collections.abc import Callable
from typing import Self

import allure

from api_layer.domain.ports import (
    IAccountPort,
    IAdminPort,
    IAuthPort,
    ICreditPort,
)
from api_layer.domain.commands import LoginCmd
from api_layer.domain.entities import AuthToken
from api_layer.domain.results import ActionResult


class BankUser:
    '''Единый бизнес фасад актора'''

    def __init__(
            self,
            auth: IAuthPort,
            admin: IAdminPort,
            accounts: IAccountPort,
            credits: ICreditPort,
            on_token_issued: Callable[[str], None] | None = None,
        ) -> None:
        self._auth = auth
        self._admin = admin
        self._accounts = accounts
        self._credits = credits
        self._on_token_issued = on_token_issued

    
    @property
    def auth(self) -> IAuthPort:
        return self._auth


    @property
    def admin(self) -> IAdminPort:
        return self._admin

    
    @property
    def accounts(self) -> IAccountPort:
        return self._accounts


    @property
    def credits(self) -> ICreditPort:
        return self._credits


    def login(self, cmd: LoginCmd) -> ActionResult[AuthToken]:
        '''Выполняет вход и при успехе прокидывает токен в сессию'''
        with allure.step(f"Авторизация пользователя '{cmd.username}'"):
            result = self._auth.login(cmd)
            if result.data is not None and self._on_token_issued is not None:
                self._on_token_issued(result.data.token)
            return result


    def authenticate(self, cmd: LoginCmd) -> Self:
        self.login(cmd).expected_status(200).unwrap()
        return self