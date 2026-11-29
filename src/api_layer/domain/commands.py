from pydantic import BaseModel, ConfigDict

from api_layer.domain.registries import UserRole


class DomainCommand(BaseModel):
    '''Базовый класс с конфигурацией моделей'''
    model_config = ConfigDict(
        frozen=True, 
        populate_by_name=True
    )

class LoginCmd(DomainCommand):
    '''Модель данных авторизации'''
    username: str
    password: str

class CreateUserCmd(DomainCommand):
    '''Модель данных создания пользователя'''
    username: str
    password: str
    role: UserRole | str

class DepositCmd(DomainCommand):
    '''Модель данных пополнения счета'''
    account_id: int
    amount: float

class TransferCmd(DomainCommand):
    '''Модель данных перевода между счетами'''
    from_account_id: int
    to_account_id: int
    amount: float

class RequestCreditCmd(DomainCommand):
    '''Модель данных запроса на кредит'''
    account_id: int
    amount: float
    term_months: int

class RepayCreditCmd(DomainCommand):
    '''Модель данных на погашение кредита'''
    credit_id: int
    account_id: int
    amount: float