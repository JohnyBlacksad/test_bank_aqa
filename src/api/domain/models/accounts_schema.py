"""Схемы DTO для `Accounts` сущности API."""

from datetime import datetime

from api.domain.models.base_schema import BaseSchema, JsonDecimal


class CreateAccountResponseSchema(BaseSchema):
    """Схема DTO для ответа создания аккаунта.

    Attributes:
        id: ID аккаунта.
        number: номер счета аккаунта.
        balance: Баланс аккаунта.
    """

    id: int
    number: str
    balance: JsonDecimal


class AccountDepositRequestSchema(BaseSchema):
    """Схема DTO для запроса на пополнение баланса аккаунта.

    Attributes:
        account_id: ID пополняемого аккаунта.
        amount: Сумма пополнения.
    """

    account_id: int
    amount: JsonDecimal


class AccountDepositResponseSchema(BaseSchema):
    """Схема DTO для ответа на пополнение баланса аккаунта.

    Attributes:
        id: ID пополненного аккаунта.
        balance: баланс пополненного аккаунта.
    """

    id: int
    balance: JsonDecimal


class AccountTransferRequestSchema(BaseSchema):
    """Схема DTO для запроса на перевод между аккаунтами.

    Переводит сумму от `from_account_id` к `to_account_id`.

    Attributes:
        from_account_id: ID аккаунта, с которого списывается сумма перевода.
        to_account_id: ID аккаунта, на который начисляется сумма перевода.
        amount: Сумма перевода.
    """

    from_account_id: int
    to_account_id: int
    amount: JsonDecimal


class AccountTransferResponseSchema(BaseSchema):
    """Схема DTO для ответа на перевод между аккаунтами.

    Содержит результат перевода от `from_account_id` к `to_account_id`.

    Attributes:
        from_account_id: ID аккаунта, с которого списана сумма перевода.
        to_account_id: ID аккаунта, на который начислена сумма перевода.
        from_account_id_balance: Баланс аккаунта списания после перевода.
    """

    from_account_id: int
    to_account_id: int
    from_account_id_balance: JsonDecimal


class TransactionSchema(BaseSchema):
    """Схема DTO для транзакции аккаунта.

    Attributes:
        transaction_id: ID транзакции.
        type: Тип транзакции.
        amount: Сумма транзакции.
        from_account_id: ID аккаунта списания суммы транзакции. Может быть `None`.
        to_account_id: ID аккаунта начисления суммы транзакции. Может быть `None`.
        created_at: `timestamp` транзакции.
        credit_id: ID кредитного счета. Может быть `None`.
    """

    transaction_id: int
    type: str
    amount: JsonDecimal
    from_account_id: int | None
    to_account_id: int | None
    created_at: datetime
    credit_id: int | None


class AccountGetTransactionsResponseSchema(BaseSchema):
    """Схема DTO для ответа на запрос списка транзакций.

    Attributes:
        id: ID аккаунта.
        number: Номер счета аккаунта.
        balance: Баланс аккаунта.
        transactions: Массив с `TransactionSchema`
    """

    id: int
    number: str
    balance: JsonDecimal
    transactions: list[TransactionSchema]
