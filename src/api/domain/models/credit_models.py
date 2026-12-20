"""Схемы DTO для `Credit` сущности API."""

from datetime import datetime

from api.domain.models.base_schema import BaseSchema, JsonDecimal


class CreateCreditRequestSchema(BaseSchema):
    """Схема DTO для запроса на создание `Credit` аккаунта.

    Attributes:
        account_id: ID аккаунта пользователя.
        amount: Сумма кредита.
        term_months: Срок кредита в месяцах.
    """

    account_id: int
    amount: JsonDecimal
    term_months: int


class CreateCreditResponseSchema(BaseSchema):
    """Схема DTO для ответа на запрос создания `Credit` аккаунта.

    Attributes:
        id: ID аккаунта пользователя. API возвращает его под именем `id`.
        amount: Сумма кредита.
        term_months: Срок кредита в месяцах.
        balance: Баланс аккаунта пользователя.
        credit_id: ID созданного кредита.
    """

    # account_id: int Расхождение с контрактом Swagger. API отдает "id"
    id: int
    amount: JsonDecimal
    term_months: int
    balance: JsonDecimal
    credit_id: int


class RepayCreditRequestSchema(BaseSchema):
    """Схема DTO для запроса на погашение кредита.

    Attributes:
        credit_id: ID кредита.
        account_id: ID аккаунта пользователя.
        amount: Сумма погашения кредита.
    """

    credit_id: int
    account_id: int
    amount: JsonDecimal


class RepayCreditResponseSchema(BaseSchema):
    """Схема DTO для ответа на запрос о погашении кредита.

    Attributes:
        credit_id: ID кредита.
        amount_deposited: Сумма погашения кредита.
    """

    credit_id: int
    amount_deposited: JsonDecimal


class CreditSchema(BaseSchema):
    """Схема DTO для элемента сущности кредита.

    Attributes:
        credit_id: ID кредита.
        account_id: ID аккаунта пользователя.
        amount: Сумма кредита.
        term_months: Срок кредита в месяцах.
        balance: Баланс аккаунта пользователя.
        created_at: `timestamp` создания кредита.
    """

    credit_id: int
    account_id: int
    amount: JsonDecimal
    term_months: int
    balance: JsonDecimal
    created_at: datetime


class CreditHistoryResponseSchema(BaseSchema):
    """Схема DTO для ответа на запрос об истории кредитов.

    Attributes:
        user_id: ID пользователя.
        credits: Массив с `CreditSchema`.
    """

    user_id: int
    credits: list[CreditSchema]
