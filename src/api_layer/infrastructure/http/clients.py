from pydantic import BaseModel, TypeAdapter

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
from api_layer.domain.registries import (
    AccountEndpoint,
    AdminEndpoint,
    ApiPrefix,
    AuthEndpoint,
    CreditEndpoint,
    Services
)
from api_layer.domain.results import ActionResult
from api_layer.infrastructure.http.session import HttpSession, TransportError

# TODO вынести утилиты в отдельную директорию

def _build_path(service: Services, endpoint: str) -> str:
    '''Утилита сборки урла'''
    return f"{ApiPrefix.V1}/{service}/{endpoint.lstrip('/')}"


def _parse_list[T: BaseModel](
        raw: ActionResult[BaseModel],
        item_type: type[T]
) -> ActionResult[list[T]]:
    '''Утилита валидации типов списков'''

    items: list[T] | None = None
    if 200 <= raw.code < 300 and raw.raw_payload:
        try:
            items = TypeAdapter(list[item_type]).validate_json(raw.raw_payload)
        except Exception as exc:
            raise TransportError(
                f"Failed to parse:\nlist[{item_type.__name__}]", 
                cause=exc,
            ) from exc

    return ActionResult(
        code=raw.code,
        metadata=raw.metadata,
        raw_payload=raw.raw_payload,
        data=items,
    )

#TODO Разнести объекты на разные файлы.
#TODO сделать базовый класс с инициализацией конструктора


class HttpAuthAdapter:
    '''Адаптер для ендпойнта аутентификации'''
    def __init__(self, session: HttpSession) -> None:
        self._session = session


    def login(self, cmd: LoginCmd) -> ActionResult[AuthToken]:
        '''Метод аутентификации'''
        path = _build_path(Services.AUTH, AuthEndpoint.LOGIN)
        return self._session.request(
            method='POST',                      # TODO убрать хардкод в реестр
            path=path,
            json_body=cmd,
            response_model=AuthToken,
        )


class HttpAdminAdapter:
    '''Адаптер для ендпойнтов Admin'''
    def __init__(self, session: HttpSession) -> None:
        self._session = session


    def create_user(self, cmd: CreateUserCmd) -> ActionResult[User]:
        '''Метод создания пользователя'''
        path = _build_path(Services.ADMIN, AdminEndpoint.CREATE)
        return self._session.request(
            method='POST',                      # TODO убрать хардкод в реестр
            path=path,
            json_body=cmd,
            response_model=User,
        )


    def get_users(self) -> ActionResult[list[User]]:
        '''Метод для получения списка пользователей'''
        path = _build_path(Services.ADMIN, AdminEndpoint.USERS)
        raw = self._session.request(
            method='GET',                       # TODO убрать хардкод в реестр
            path=path,
        )
        return _parse_list(raw, User)


    def delete_user(self, user_id: int) -> ActionResult[None]:
        '''Метод для удаления пользователя по ID'''
        endpoint = AdminEndpoint.USER_BY_ID.format(id=user_id)
        path = _build_path(Services.ADMIN, endpoint)
        return self._session.request(
            method='DELETE',                    # TODO убрать хардкод в реестр
            path=path,
        )

    def delete_all_user(self) -> ActionResult[None]:
        '''Метод для удаления всех пользователей'''
        path = _build_path(Services.ADMIN, AdminEndpoint.USERS)
        return self._session.request(
            method='DELETE',                    # TODO убрать хардкод в реестр
            path=path
        )


class HttpAccountAdapter:
    '''Адаптер для эндпойнтов Account'''
    def __init__(self, session: HttpSession):
        self._session = session


    def create_account(self) -> ActionResult[Account]:
        '''Метод создания аккаунта'''
        path = _build_path(Services.ACCOUNTS, AccountEndpoint.CREATE)
        return self._session.request(
            method='POST',                      # TODO убрать хардкод в реестр
            path=path,
            response_model=Account,
        )


    def deposit(self, cmd: DepositCmd) -> ActionResult[Account]:
        '''Метод пополнения баланса'''
        path = _build_path(Services.ACCOUNTS, AccountEndpoint.DEPOSIT)
        return self._session.request(
            method='POST',                      # TODO убрать хардкод в реестр
            path=path,
            json_body=cmd,
            response_model=Account,
        )


    def transfer(self, cmd: TransferCmd) -> ActionResult[None]:
        '''Метод для перевода денег со своего счета'''
        path = _build_path(Services.ACCOUNTS, AccountEndpoint.TRANSFER)
        return self._session.request(
            method='POST',                      # TODO убрать хардкод в реестр
            path=path,
            json_body=cmd,
        )

    def get_transactions(self, account_id: int) -> ActionResult[list[Transaction]]:
        '''Метод для получения списка транзакций'''
        endpoint = AccountEndpoint.TRANSACTIONS_BY_ID.format(id=account_id)
        path = _build_path(Services.ACCOUNTS, endpoint)
        raw = self._session.request(
            method='GET',                       # TODO убрать хардкод в реестр
            path=path,
        )
        return _parse_list(raw, Transaction)


class HttpCreditAdapter:
    '''Адаптер для эндпойнтов Credit'''
    def __init__(self, session: HttpSession):
        self._session = session


    def request_credit(self, cmd: RequestCreditCmd) -> ActionResult[Credit]:
        '''Метод для запроса кредита'''
        path = _build_path(Services.CREDIT, CreditEndpoint.REQUEST)
        return self._session.request(
            method='POST',                      # TODO убрать хардкод в реестр
            path=path,
            json_body=cmd,
            response_model=Credit,
        )


    def repay_credit(self, cmd: RepayCreditCmd) -> ActionResult[Credit]:
        '''Метод для оплаты по кредиту'''
        path = _build_path(Services.CREDIT, CreditEndpoint.REPAY)
        return self._session.request(
            method='POST',                      # TODO убрать хардкод в реестр
            path=path,
            json_body=cmd,
            response_model=Credit
        )


    def get_history(self) -> ActionResult[list[Credit]]:
        '''Метод для получения списка операций по кредиту'''
        path = _build_path(Services.CREDIT, CreditEndpoint.HISTORY)
        raw = self._session.request(
            method='GET',                       # TODO убрать хардкод в реестр
            path=path
        )
        return _parse_list(raw, Credit)