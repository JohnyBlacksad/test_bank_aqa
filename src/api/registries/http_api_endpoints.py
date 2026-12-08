from enum import StrEnum


class AuthEndpoints(StrEnum):
    AUTH = "auth/token/login"


class AdminEndpoints(StrEnum):
    CREATE_USER = "admin/create"
    USERS = "admin/users"
    DELETE_USER = "admin/users/{user_id}"


class AccountEndpoints(StrEnum):
    CREATE_ACCOUNT = "account/create"
    DEPOSIT = "account/deposit"
    TRANSFER = "account/transfer"
    TRANSACTIONS = "account/transactions/{account_id}"


class CreditEndpoints(StrEnum):
    CREATE_CREDIT = "credit/request"
    PAY_CREDIT = "credit/repay"
    CREDIT_HISTORY = "credit/history"
