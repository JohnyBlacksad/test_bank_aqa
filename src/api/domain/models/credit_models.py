from datetime import datetime
from decimal import Decimal

from api.domain.models.base_schema import BaseSchema


class CreateCreditRequestSchema(BaseSchema):
    account_id: int
    amount: Decimal
    term_months: int


class CreateCreditResponseSchema(BaseSchema):
    account_id: int
    amount: Decimal
    term_months: int
    balance: Decimal
    credit_id: int


class RepayCreditRequestSchema(BaseSchema):
    credit_id: int
    account_id: int
    amount: Decimal


class RepayCreditResponseSchema(BaseSchema):
    credit_id: int
    amount_deposited: Decimal


class CreditSchema(BaseSchema):
    credit_id: int
    account_id: int
    amount: Decimal
    term_months: int
    balance: Decimal
    created_at: datetime


class CreditHistoryResponseSchema(BaseSchema):
    user_id: int
    credits: list[CreditSchema]
