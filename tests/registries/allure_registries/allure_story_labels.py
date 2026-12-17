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

    LOGIN = "Вход пользователя и админа"
    ADMIN_ACCESS_CONTROL = "Контроль доступа к админ-эндпоинтам"
    USER_CREATION = "Создание пользователя и валидация"
    USER_LISTING = "Список пользователей"
    USER_DELETION = "Удаление пользователя и каскадная очистка"
    ACCOUNT_CREATION = "Создание счёта и его лимиты"
    ACCOUNT_DEPOSIT = "Пополнение счёта и границы суммы"
    ACCOUNT_TRANSFER = "Внутренние и внешние переводы"
    TRANSACTION_HISTORY = "Проверка истории операций"
    CREDIT_REQUEST = "Заявка на кредит и права доступа"
    CREDIT_REPAYMENT = "Полное погашение кредита"
    CREDIT_HISTORY = "Проверка истории кредитов"
