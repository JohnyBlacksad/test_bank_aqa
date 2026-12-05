from enum import StrEnum


class AuthEndpoints(StrEnum):
    AUTH = "auth/token/login"


class AdminEndpoints(StrEnum):
    CREATE_USER = "admin/create"
    USERS = "admin/users"
    DELETE_USER = "admin/users/{id}"


class AccountEndpoints(StrEnum):
    CREATE_ACCOUNT = "account/create"
    DEPOSIT = "account/deposit"
    TRANSFER = "account/transfer"
    TRANSACTIONS = "account/transactions/{id}"


class CreditEndpoints(StrEnum):
    CREATE_CREDIT = "credit/request"
    PAY_CREDIT = "credit/repay"
    CREDIT_HISTORY = "credit/history"
