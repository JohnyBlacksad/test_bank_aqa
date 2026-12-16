"""Реестр HTTP-эндпоинтов API."""

from enum import StrEnum


class AuthEndpoints(StrEnum):
    """Эндпоинты аутентификации."""

    AUTH = "auth/token/login"


class AdminEndpoints(StrEnum):
    """Эндпоинты администрирования пользователей."""

    CREATE_USER = "admin/create"
    USERS = "admin/users"
    DELETE_USER = "admin/users/{user_id}"


class AccountEndpoints(StrEnum):
    """Эндпоинты операций над счетами."""

    CREATE_ACCOUNT = "account/create"
    DEPOSIT = "account/deposit"
    TRANSFER = "account/transfer"
    TRANSACTIONS = "account/transactions/{account_id}"


class CreditEndpoints(StrEnum):
    """Эндпоинты операций с кредитами."""

    CREATE_CREDIT = "credit/request"
    PAY_CREDIT = "credit/repay"
    CREDIT_HISTORY = "credit/history"
