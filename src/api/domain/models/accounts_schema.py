from datetime import datetime

from api.domain.models.base_schema import BaseSchema, JsonDecmal


class CreateAccountResponseSchema(BaseSchema):
    id: int
    number: str
    balance: JsonDecmal


class AccountDepositRequestSchema(BaseSchema):
    account_id: int
    amount: JsonDecmal


class AccountDepositResponseSchema(BaseSchema):
    id: int
    balance: JsonDecmal


class AccountTransferRequestSchema(BaseSchema):
    from_account_id: int
    to_account_id: int
    amount: JsonDecmal


class AccountTransferResponseSchema(BaseSchema):
    from_account_id: int
    to_account_id: int
    from_account_id_balance: JsonDecmal


class TransactionSchema(BaseSchema):
    transaction_id: int
    type: str
    amount: JsonDecmal
    from_account_id: int | None
    to_account_id: int
    created_at: datetime
    credit_id: int | None


class AccountGetTransactionsResponseSchema(BaseSchema):
    id: int
    number: str
    balance: JsonDecmal
    transactions: list[TransactionSchema]
