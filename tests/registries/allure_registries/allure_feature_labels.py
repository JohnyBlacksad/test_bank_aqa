"""Метки Allure `feature` для отчётов."""

from enum import StrEnum


class AllureFeature(StrEnum):
    """Метки уровня «фича» продукта.

    Attributes:
        ADMIN: Управление пользователями.
        AUTH: Аутентификация и авторизация.
        ACCOUNTS: Счета и переводы.
        CREDIT: Кредитные операции.
    """

    ADMIN = "Управление пользователями"
    AUTH = "Аутентификация и авторизация"
    ACCOUNTS = "Банковские счета и переводы"
    CREDIT = "Кредитные операции"
