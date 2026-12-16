"""Реестр типов транзакций, возвращаемых API."""

from enum import StrEnum


class TransactionType(StrEnum):
    """Типы транзакций в истории аккаунта."""

    DEPOSIT = "deposit"
    TRANSFER_OUT = "transfer_out"
    TRANSFER_IN = "transfer_in"
    CREDIT_ISSUANCE = "credit_issuance"
    CREDIT_REPAYMENT = "credit_repayment"
