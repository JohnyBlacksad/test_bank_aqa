from datetime import datetime

from api.domain.models.base_schema import BaseSchema, JsonDecimal


class CreateAccountResponseSchema(BaseSchema):
    id: int
    number: str
    balance: JsonDecimal


class AccountDepositRequestSchema(BaseSchema):
    account_id: int
    amount: JsonDecimal


class AccountDepositResponseSchema(BaseSchema):
    id: int
    balance: JsonDecimal


class AccountTransferRequestSchema(BaseSchema):
    from_account_id: int
    to_account_id: int
    amount: JsonDecimal


class AccountTransferResponseSchema(BaseSchema):
    from_account_id: int
    to_account_id: int
    from_account_id_balance: JsonDecimal


class TransactionSchema(BaseSchema):
    transaction_id: int
    type: str
    amount: JsonDecimal
    from_account_id: int | None
    to_account_id: int
    created_at: datetime
    credit_id: int | None


class AccountGetTransactionsResponseSchema(BaseSchema):
    id: int
    number: str
    balance: JsonDecimal
    transactions: list[TransactionSchema]
