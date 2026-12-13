from enum import StrEnum


class CreditErrors(StrEnum):
    ROLE_REQUIRED = "ROLE_CREDIT"
    AMOUNT_RANGE = "Amount must be between {min} and {max}"
    TERM_RANGE = "Term months must be between {min} and {max}"
    ONE_ACTIVE_CREDIT = "Only one active credit allowed per user"
    REPAYMENT_NOT_ENOUGH = "The amount is not enough"
    ALREADY_REPAID = "The credit has already been repaid"
