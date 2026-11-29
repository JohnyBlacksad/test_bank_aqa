from datetime import datetime
from pydantic import BaseModel, ConfigDict
from api_layer.domain.registries import UserRole


class DomainEntity(BaseModel):
    '''Базовая модель с конфигурацией'''
    
    model_config = ConfigDict(
        frozen=True, 
        populate_by_name=True
    )


class User(DomainEntity):
    id: int
    username: str
    role: UserRole

class AuthToken(DomainEntity):
    token: str
    user: User

class Account(DomainEntity):
    id: int
    number: str
    balance: float

class Transaction(DomainEntity):
    id: int
    type: str
    amount: float
    from_account_id: int | None = None
    to_account_id: int | None = None
    created_at: datetime

class Credit(DomainEntity):
    id: int
    account_id: int
    amount: float
    term_months: int
    balance: float
    created_at: datetime