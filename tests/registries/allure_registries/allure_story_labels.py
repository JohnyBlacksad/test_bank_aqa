"""Метки Allure `story` для отчётов."""

from enum import StrEnum


class AllureStory(StrEnum):
    """Метки уровня «история» — конкретная проверяемая возможность.

    Attributes:
        LOGIN: Вход пользователя и админа.
        ADMIN_ACCESS_CONTROL: Доступ к админ-эндпоинтам.
        USER_CREATION: Создание пользователя и валидация.
        USER_LISTING: Список пользователей.
        USER_DELETION: Удаление пользователя и каскадная очистка.
        ACCOUNT_CREATION: Создание счёта и его лимиты.
        ACCOUNT_DEPOSIT: Пополнение счёта и границы суммы.
        ACCOUNT_TRANSFER: Внутренние и внешние переводы.
        TRANSACTION_HISTORY: История операций.
        CREDIT_REQUEST: Заявка на кредит и права доступа.
        CREDIT_REPAYMENT: Полное погашение кредита.
        CREDIT_HISTORY: История кредитов.
    """

    LOGIN = "User & Admin Login"
    ADMIN_ACCESS_CONTROL = "Admin access control"
    USER_CREATION = "User Creation & Validation"
    USER_LISTING = "Users Listing"
    USER_DELETION = "User Deletion & Cascade Cleanup"
    ACCOUNT_CREATION = "Bank Account Creation & Limits"
    ACCOUNT_DEPOSIT = "Account Deposit & Boundaries"
    ACCOUNT_TRANSFER = "Internal & External Transfers"
    TRANSACTION_HISTORY = "Transaction History Verification"
    CREDIT_REQUEST = "Credit Request & Eligibility"
    CREDIT_REPAYMENT = "Full Credit Repayment"
    CREDIT_HISTORY = "Credit History Verification"
