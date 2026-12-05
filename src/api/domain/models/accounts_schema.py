from datetime import datetime
from decimal import Decimal

from api.domain.models.base_schema import BaseSchema


class CreateAccountResponseSchema(BaseSchema):
    id: int
    number: str
    balance: Decimal


class AccountDepositRequestSchema(BaseSchema):
    account_id: int
    amount: Decimal


class AccountDepositResponseSchema(BaseSchema):
    id: int
    balance: Decimal


class AccountTransferRequestSchema(BaseSchema):
    from_account_id: int
    to_account_id: int
    amount: Decimal


class AccountTransferResponseSchema(BaseSchema):
    from_account_id: int
    to_account_id: int
    from_account_id_balance: Decimal


class TransactionSchema(BaseSchema):
    transaction_id: int
    type: str
    amount: Decimal
    from_account_id: int
    to_account_id: int
    create_at: datetime


class AccountGetTransactionsResponseSchema(BaseSchema):
    id: int
    number: str
    balance: Decimal
    transactions: list[TransactionSchema]
