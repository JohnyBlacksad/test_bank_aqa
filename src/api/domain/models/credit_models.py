from datetime import datetime

from api.domain.models.base_schema import BaseSchema, JsonDecimal


class CreateCreditRequestSchema(BaseSchema):
    account_id: int
    amount: JsonDecimal
    term_months: int


class CreateCreditResponseSchema(BaseSchema):
    id: int  # Расхождение с контрактом Swagger. API отдает "id"
    amount: JsonDecimal
    term_months: int
    balance: JsonDecimal
    credit_id: int


class RepayCreditRequestSchema(BaseSchema):
    credit_id: int
    account_id: int
    amount: JsonDecimal


class RepayCreditResponseSchema(BaseSchema):
    credit_id: int
    amount_deposited: JsonDecimal


class CreditSchema(BaseSchema):
    credit_id: int
    account_id: int
    amount: JsonDecimal
    term_months: int
    balance: JsonDecimal
    created_at: datetime


class CreditHistoryResponseSchema(BaseSchema):
    user_id: int
    credits: list[CreditSchema]
