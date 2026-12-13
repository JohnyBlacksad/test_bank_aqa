from enum import StrEnum


class AccountErrors(StrEnum):
    DEPOSIT_AMOUNT_POSITIVE = "Amount must be greater than 0"
    DEPOSIT_AMOUNT_RANGE = "Amount must be between {min} and {max}"
    TRANSFER_AMOUNT_RANGE = "Amount must be between {min} and {max}"
    INSUFFICIENT_FUNDS = "Insufficient funds"
    MAX_ACCOUNTS_REACHED = "User already has maximum number of accounts(2)"
