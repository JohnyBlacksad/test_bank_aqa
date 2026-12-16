"""Ошибки кредитования и погашения."""

from http import HTTPStatus

from tests.registries.errors.base import BankError


class CreditErrors(BankError):
    """Ошибки заявок на кредит и их погашения."""

    ROLE_REQUIRED = ("ROLE_CREDIT", HTTPStatus.FORBIDDEN)
    AMOUNT_RANGE = ("Amount must be between {min} and {max}", HTTPStatus.BAD_REQUEST)
    TERM_RANGE = ("Term months must be between {min} and {max}", HTTPStatus.BAD_REQUEST)
    ONE_ACTIVE_CREDIT = ("Only one active credit allowed per user", HTTPStatus.NOT_FOUND)
    REPAYMENT_NOT_ENOUGH = ("The amount is not enough", HTTPStatus.UNPROCESSABLE_ENTITY)
    ALREADY_REPAID = ("The credit has already been repaid", HTTPStatus.CONFLICT)
