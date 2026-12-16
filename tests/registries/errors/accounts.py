"""Ошибки операций со счетами."""

from http import HTTPStatus

from tests.registries.errors.base import BankError


class AccountErrors(BankError):
    """Ошибки пополнения и перевода средств.

    Сообщения с `{min}` и `{max}` заполняются фактическими границами диапазона.
    """

    DEPOSIT_AMOUNT_POSITIVE = ("Amount must be greater than 0", HTTPStatus.BAD_REQUEST)
    DEPOSIT_AMOUNT_RANGE = ("Amount must be between {min} and {max}", HTTPStatus.BAD_REQUEST)
    TRANSFER_AMOUNT_RANGE = ("Amount must be between {min} and {max}", HTTPStatus.BAD_REQUEST)
    INSUFFICIENT_FUNDS = ("Insufficient funds", HTTPStatus.UNPROCESSABLE_ENTITY)
    MAX_ACCOUNTS_REACHED = ("User already has maximum number of accounts(2)", HTTPStatus.CONFLICT)
