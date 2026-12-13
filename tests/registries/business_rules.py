from dataclasses import dataclass
from decimal import Decimal
from enum import StrEnum
from typing import ClassVar


@dataclass(frozen=True, slots=True)
class LimitRange[LimitT]:
    min: LimitT
    max: LimitT


class BankLimits:
    DEPOSIT_AMOUNT: ClassVar[LimitRange[Decimal]] = LimitRange(Decimal("1000"), Decimal("9000"))
    TRANSFER_AMOUNT: ClassVar[LimitRange[Decimal]] = LimitRange(Decimal("500"), Decimal("10000"))
    CREDIT_AMOUNT: ClassVar[LimitRange[Decimal]] = LimitRange(Decimal("5000"), Decimal("15000"))
    CREDIT_TERM_MONTHS: ClassVar[LimitRange[int]] = LimitRange(1, 60)


class BackendErrorTemplate(StrEnum):
    INVALID_CREDENTIALS = "Invalid credentials"
    DEPOSIT_AMOUNT_POSITIVE = "Amount must be greater than 0"
    DEPOSIT_AMOUNT_RANGE = "Amount must be between {min} and {max}"
    TRANSFER_AMOUNT_RANGE = "Amount must be between {min} and {max}"
    INSUFFICIENT_FUNDS = "Insufficient funds"
    CREDIT_ROLE_REQUIRED = "ROLE_CREDIT"
    CREDIT_AMOUNT_RANGE = "Amount must be between {min} and {max}"
    CREDIT_TERM_RANGE = "Term months must be between {min} and {max}"
    ONE_ACTIVE_CREDIT = "Only one active credit allowed per user"
    REPAYMENT_NOT_ENOUGH = "The amount is not enough"
    CREDIT_ALREADY_REPAID = "The credit has already been repaid"
    MAX_ACCOUNTS_REACHED = "User already has maximum number of accounts(2)"
