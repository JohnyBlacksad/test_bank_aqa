from collections.abc import Callable

from api_layer.application.actions import (
    AccountActions,
    AdminActions,
    AuthActions,
    CreditActions,
)
from api_layer.domain.ports import (
    IAccountPort, 
    IAdminPort, 
    IAuthPort, 
    ICreditPort
)


class BankUser:
    """Корень композиции актора"""

    def __init__(
            self,
            auth_port: IAuthPort,
            admin_port: IAdminPort,
            account_port: IAccountPort,
            credit_port: ICreditPort,
            on_token_issued: Callable[[str], None] | None = None,
        ) -> None:

        self._auth_port = auth_port
        self._admin_port = admin_port
        self._account_port = account_port
        self._credit_port = credit_port
        self._on_token_issued = on_token_issued

        self._auth: AuthActions | None = None
        self._admin: AdminActions | None = None
        self._accounts: AccountActions | None = None
        self._credits: CreditActions | None = None

    @property
    def auth(self) -> AuthActions:

        if self._auth is None:
            self._auth = AuthActions(self._auth_port, self._on_token_issued)
        return self._auth

    @property
    def admin(self) -> AdminActions:

        if self._admin is None:
            self._admin = AdminActions(self._admin_port)
        return self._admin

    @property
    def accounts(self) -> AccountActions:

        if self._accounts is None:
            self._accounts = AccountActions(self._account_port)
        return self._accounts

    @property
    def credits(self) -> CreditActions:

        if self._credits is None:
            self._credits = CreditActions(self._credit_port)
        return self._credits
