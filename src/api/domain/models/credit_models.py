from datetime import datetime

from api.domain.models.base_schema import BaseSchema, JsonDecmal


class CreateCreditRequestSchema(BaseSchema):
    account_id: int
    amount: JsonDecmal
    term_months: int


class CreateCreditResponseSchema(BaseSchema):
    id: int  # Расхождение с контрактом Swagger. API отдает "id"
    amount: JsonDecmal
    term_months: int
    balance: JsonDecmal
    credit_id: int


class RepayCreditRequestSchema(BaseSchema):
    credit_id: int
    account_id: int
    amount: JsonDecmal


class RepayCreditResponseSchema(BaseSchema):
    credit_id: int
    amount_deposited: JsonDecmal


class CreditSchema(BaseSchema):
    credit_id: int
    account_id: int
    amount: JsonDecmal
    term_months: int
    balance: JsonDecmal
    created_at: datetime


class CreditHistoryResponseSchema(BaseSchema):
    user_id: int
    credits: list[CreditSchema]
